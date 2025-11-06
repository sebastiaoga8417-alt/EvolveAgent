# Multi-Agent Observability System

A real-time observability system for monitoring multiple Claude Code agents. This system captures, stores, and visualizes events from multiple AI agents in a centralized dashboard.

## Architecture

The system consists of three main components:

1. **Server** (`/apps/server`) - Collects and broadcasts agent events
2. **Client** (`/apps/client`) - Real-time dashboard for visualization
3. **Agent Hooks** (`/.claude`) - Event emitters integrated with Claude Code

### Data Flow

```
Claude Code Agents → Hooks (Python) → Server (Bun + SQLite) → WebSocket → Dashboard (Vue)
```

## Technology Stack

- **Server**: Bun, ElysiaJS, SQLite
- **Client**: Vue 3, Vite, TailwindCSS
- **Agent Hooks**: Python (with `uv` package manager)
- **Real-time**: WebSockets

## Prerequisites

- [Bun](https://bun.sh) (v1.0.0+)
- [Node.js](https://nodejs.org) (v18.0.0+)
- [uv](https://github.com/astral-sh/uv) (Python package manager)
- [Claude Code](https://docs.claude.com/en/docs/claude-code) configured
- Anthropic API Key (for event summarization)

## Installation

### 1. Install Dependencies

```bash
# Install Bun (if not already installed)
curl -fsSL https://bun.sh/install | bash

# Install uv for Python (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install server dependencies
cd apps/server
bun install
cd ../..

# Install client dependencies
cd apps/client
npm install
cd ../..
```

### 2. Configure Environment Variables

Create `.env` file in `apps/server`:

```bash
# apps/server/.env
PORT=4000
```

Create `.env` file in `/.claude/hooks`:

```bash
# .claude/hooks/.env
ANTHROPIC_API_KEY=your_api_key_here
SERVER_URL=http://localhost:4000
```

### 3. Set Up Claude Code Hooks

The hooks are already configured in `.claude/settings.json`. Make sure the Python script is executable:

```bash
chmod +x .claude/hooks/send_event.py
```

## Running the System

### Start the Server

```bash
cd apps/server
bun run dev
```

The server will start on `http://localhost:4000`

### Start the Dashboard

In a new terminal:

```bash
cd apps/client
npm run dev
```

The dashboard will open at `http://localhost:5173`

### Use Claude Code with Observability

Simply use Claude Code as normal. All agent actions will automatically be sent to the observability system through the configured hooks.

## API Endpoints

### POST /events

Receives events from agent hooks.

**Request Body:**
```json
{
  "source_app": "my-project",
  "session_id": "unique-session-id",
  "hook_event_type": "PreToolUse",
  "payload": {},
  "summary": "Agent is about to read a file"
}
```

**Response:**
```json
{
  "success": true,
  "event": {
    "id": 1,
    "source_app": "my-project",
    "session_id": "unique-session-id",
    "hook_event_type": "PreToolUse",
    "payload": "{}",
    "summary": "Agent is about to read a file",
    "timestamp": 1699564800000
  }
}
```

### WebSocket /stream

Streams real-time events to connected clients.

**Initial Message (on connect):**
```json
{
  "type": "initial",
  "data": [/* last 50 events */]
}
```

**Event Message (real-time):**
```json
{
  "type": "event",
  "data": {/* new event */}
}
```

## Dashboard Features

- **Real-time Event Stream**: See all agent actions as they happen
- **Session Color Coding**: Each agent session has a unique color for easy tracking
- **Event Type Badges**: Visual indicators for different hook events
- **AI-Generated Summaries**: Human-readable descriptions of agent actions
- **Persistent History**: All events stored in SQLite database
- **Auto-scroll**: Dashboard automatically follows latest events

## Project Structure

```
/
├── .claude/
│   ├── hooks/
│   │   └── send_event.py          # Python script to send events to server
│   └── settings.json               # Claude Code hooks configuration
├── apps/
│   ├── client/                     # Vue 3 Dashboard
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── EventRow.vue
│   │   │   │   └── EventStream.vue
│   │   │   ├── composables/
│   │   │   │   └── useWebSocket.ts
│   │   │   ├── App.vue
│   │   │   └── main.ts
│   │   ├── package.json
│   │   └── vite.config.ts
│   └── server/                     # Bun Server
│       ├── src/
│       │   ├── db.ts               # SQLite database layer
│       │   └── index.ts            # ElysiaJS server
│       └── package.json
└── README_OBSERVABILITY.md
```

## Customization

### Adding New Event Types

1. Add the event type to `.claude/settings.json` hooks
2. No changes needed in server or client - they handle any event type

### Changing Summarization Model

Edit `.claude/hooks/send_event.py` and change the model name:

```python
model="claude-3-5-haiku-20241022"  # Change to your preferred model
```

### Styling the Dashboard

Edit `apps/client/src/App.vue` and component files. The system uses TailwindCSS for styling.

## Troubleshooting

### Events not appearing in dashboard

1. Check server is running on port 4000
2. Check WebSocket connection in browser console
3. Verify `ANTHROPIC_API_KEY` is set in `.claude/hooks/.env`

### Python script errors

1. Ensure `uv` is installed and in PATH
2. Check `.claude/hooks/.env` has correct values
3. Run manually: `uv run .claude/hooks/send_event.py --source-app test --event-type test`

### Database issues

Delete `apps/server/events.db` to reset. The database will be recreated on next server start.

## Contributing

Feel free to extend this system with:
- Advanced filtering and search
- Event replay functionality
- Performance metrics and analytics
- Multi-server support for distributed systems

## License

MIT
