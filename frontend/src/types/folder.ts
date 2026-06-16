/**
 * Folder type — mirrors the FolderResponse Pydantic schema from the backend.
 *
 * Keeping frontend types in sync with backend schemas means TypeScript can catch
 * mismatches at compile time (e.g., if you try to access a field that doesn't exist).
 * The backend is the source of truth — if the schema changes there, update this too.
 */
export interface Folder {
  id: number;           // unique identifier — used to reference this folder in API calls
  user_id: number;      // which user owns this folder
  title: string;        // the display name (e.g. "Google SWE Intern 2026")
  description: string | null;  // optional context; null if not provided
  created_at: string;   // ISO 8601 datetime string (e.g. "2026-06-15T22:00:00Z")
  updated_at: string;   // updated automatically by the backend on every PATCH
}
