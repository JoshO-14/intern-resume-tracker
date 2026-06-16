/**
 * Entry type — mirrors the EntryResponse Pydantic schema from the backend.
 *
 * An Entry is a single progress log within a folder — the raw text the user
 * writes about what they worked on. The AI features in later tasks will use
 * this content to generate resume bullets and follow-up questions.
 */
export interface Entry {
  id: number;             // unique identifier — used to reference this entry in API calls
  folder_id: number;      // which folder this entry belongs to
  user_id: number;        // which user wrote this entry
  content: string;        // the progress log text
  date: string | null;    // optional work date (YYYY-MM-DD) — when the work happened
  created_at: string;     // ISO 8601 datetime — when the entry was written
  updated_at: string;
}
