import { Database } from "bun:sqlite";

export interface Event {
  id?: number;
  source_app: string;
  session_id: string;
  hook_event_type: string;
  payload: string; // JSON string
  chat?: string; // JSON string, nullable
  summary?: string; // nullable
  timestamp: number;
}

// Initialize SQLite database
const db = new Database("events.db", { create: true });

// Create events table if it doesn't exist
db.run(`
  CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_app TEXT NOT NULL,
    session_id TEXT NOT NULL,
    hook_event_type TEXT NOT NULL,
    payload TEXT NOT NULL,
    chat TEXT,
    summary TEXT,
    timestamp INTEGER NOT NULL
  )
`);

// Create index for faster queries
db.run(`
  CREATE INDEX IF NOT EXISTS idx_session_id ON events(session_id)
`);

db.run(`
  CREATE INDEX IF NOT EXISTS idx_timestamp ON events(timestamp DESC)
`);

/**
 * Insert a new event into the database
 */
export function insertEvent(event: Omit<Event, "id">): Event {
  const stmt = db.prepare(`
    INSERT INTO events (source_app, session_id, hook_event_type, payload, chat, summary, timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?)
  `);

  const result = stmt.run(
    event.source_app,
    event.session_id,
    event.hook_event_type,
    event.payload,
    event.chat || null,
    event.summary || null,
    event.timestamp
  );

  // Return the event with the generated ID
  return {
    ...event,
    id: Number(result.lastInsertRowid),
  };
}

/**
 * Get the most recent N events
 */
export function getRecentEvents(limit: number = 50): Event[] {
  const stmt = db.prepare(`
    SELECT * FROM events
    ORDER BY timestamp DESC
    LIMIT ?
  `);

  const rows = stmt.all(limit) as Event[];
  return rows;
}

/**
 * Get events by session ID
 */
export function getEventsBySession(sessionId: string): Event[] {
  const stmt = db.prepare(`
    SELECT * FROM events
    WHERE session_id = ?
    ORDER BY timestamp DESC
  `);

  const rows = stmt.all(sessionId) as Event[];
  return rows;
}

/**
 * Get total event count
 */
export function getEventCount(): number {
  const result = db.query("SELECT COUNT(*) as count FROM events").get() as { count: number };
  return result.count;
}

export { db };
