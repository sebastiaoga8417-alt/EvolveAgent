import { Elysia } from "elysia";
import { cors } from "@elysiajs/cors";
import { insertEvent, getRecentEvents, type Event } from "./db";

const PORT = process.env.PORT || 4000;

const app = new Elysia()
  .use(cors())

  // Health check endpoint
  .get("/", () => ({
    status: "ok",
    message: "Multi-Agent Observability Server",
    version: "1.0.0",
  }))

  // POST /events - Receive events from agent hooks
  .post("/events", async ({ body, server }) => {
    try {
      const eventData = body as any;

      // Validate required fields
      if (!eventData.source_app || !eventData.session_id || !eventData.hook_event_type) {
        return {
          success: false,
          error: "Missing required fields: source_app, session_id, hook_event_type",
        };
      }

      // Prepare event for database
      const event: Omit<Event, "id"> = {
        source_app: eventData.source_app,
        session_id: eventData.session_id,
        hook_event_type: eventData.hook_event_type,
        payload: JSON.stringify(eventData.payload || {}),
        chat: eventData.chat ? JSON.stringify(eventData.chat) : undefined,
        summary: eventData.summary || null,
        timestamp: Date.now(),
      };

      // Save to database
      const savedEvent = insertEvent(event);

      // Broadcast to all WebSocket clients
      server?.publish("events", JSON.stringify({
        type: "event",
        data: savedEvent,
      }));

      console.log(`📨 Event received: ${savedEvent.hook_event_type} from ${savedEvent.source_app} (session: ${savedEvent.session_id.substring(0, 8)}...)`);

      return {
        success: true,
        event: savedEvent,
      };
    } catch (error) {
      console.error("Error saving event:", error);
      return {
        success: false,
        error: error instanceof Error ? error.message : "Unknown error",
      };
    }
  })

  // WebSocket /stream - Stream events to dashboard clients
  .ws("/stream", {
    open(ws) {
      console.log("🔌 Dashboard client connected");

      // Subscribe to events topic
      ws.subscribe("events");

      // Send initial data (last 50 events)
      const recentEvents = getRecentEvents(50);
      ws.send(JSON.stringify({
        type: "initial",
        data: recentEvents,
      }));
    },

    message(ws, message) {
      // Handle incoming messages from clients if needed
      console.log("📩 Received message from client:", message);
    },

    close(ws) {
      console.log("🔌 Dashboard client disconnected");
      ws.unsubscribe("events");
    },
  })

  .listen(PORT);

console.log(`
🚀 Multi-Agent Observability Server running!

📡 HTTP API: http://localhost:${PORT}
🔌 WebSocket: ws://localhost:${PORT}/stream

Ready to receive events from Claude Code agents...
`);
