#!/usr/bin/env python3
"""
Agent Hook Script - Sends events to the Observability Server

This script is called by Claude Code hooks to send event data to the
observability server for real-time monitoring.
"""

import sys
import json
import argparse
import os
from urllib import request, error
from typing import Dict, Any

# Configuration
SERVER_URL = os.environ.get("SERVER_URL", "http://localhost:4000")
EVENTS_ENDPOINT = f"{SERVER_URL}/events"
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")


def summarize_event(event_payload: Dict[str, Any]) -> str:
    """
    Use Claude to generate a concise summary of the event.

    Args:
        event_payload: The full event payload

    Returns:
        A one-sentence human-readable summary
    """
    if not ANTHROPIC_API_KEY:
        return "Summary unavailable (no API key)"

    try:
        # Create a concise prompt for summarization
        prompt = f"""Summarize the following agent tool event in one short, human-readable sentence (max 100 characters).
Focus on the action and file/tool being used.

Event: {json.dumps(event_payload, indent=2)}

Summary:"""

        # Call Claude API
        api_url = "https://api.anthropic.com/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01"
        }

        payload = {
            "model": "claude-3-5-haiku-20241022",
            "max_tokens": 100,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }

        req = request.Request(
            api_url,
            data=json.dumps(payload).encode('utf-8'),
            headers=headers,
            method='POST'
        )

        with request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))
            summary = result['content'][0]['text'].strip()
            return summary

    except Exception as e:
        return f"Summary error: {str(e)[:50]}"


def send_event(source_app: str, event_type: str, payload: Dict[str, Any], should_summarize: bool = False):
    """
    Send an event to the observability server.

    Args:
        source_app: The application/project name
        event_type: The hook event type (e.g., PreToolUse, PostToolUse)
        payload: The event payload data
        should_summarize: Whether to generate an AI summary
    """
    # Generate session ID from environment or payload
    session_id = os.environ.get("CLAUDE_SESSION_ID", payload.get("sessionId", "unknown"))

    # Build event data
    event_data = {
        "source_app": source_app,
        "session_id": session_id,
        "hook_event_type": event_type,
        "payload": payload,
    }

    # Generate summary if requested and event type is tool-related
    if should_summarize and any(keyword in event_type.lower() for keyword in ['tool', 'notification']):
        summary = summarize_event(payload)
        event_data["summary"] = summary

    # Send to server
    try:
        req = request.Request(
            EVENTS_ENDPOINT,
            data=json.dumps(event_data).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )

        with request.urlopen(req, timeout=3) as response:
            result = json.loads(response.read().decode('utf-8'))

            if result.get('success'):
                print(f"✓ Event sent: {event_type}", file=sys.stderr)
            else:
                print(f"✗ Event failed: {result.get('error')}", file=sys.stderr)

    except error.HTTPError as e:
        print(f"✗ HTTP Error {e.code}: {e.reason}", file=sys.stderr)
    except error.URLError as e:
        print(f"✗ Connection Error: {e.reason}", file=sys.stderr)
    except Exception as e:
        print(f"✗ Error sending event: {str(e)}", file=sys.stderr)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Send agent events to observability server")
    parser.add_argument("--source-app", required=True, help="Application/project name")
    parser.add_argument("--event-type", required=True, help="Hook event type")
    parser.add_argument("--summarize", action="store_true", help="Generate AI summary")

    args = parser.parse_args()

    # Read event payload from stdin
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("✗ Error: Invalid JSON from stdin", file=sys.stderr)
        sys.exit(1)

    # Send the event
    send_event(
        source_app=args.source_app,
        event_type=args.event_type,
        payload=payload,
        should_summarize=args.summarize
    )


if __name__ == "__main__":
    main()
