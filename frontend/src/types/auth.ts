/**
 * Represents the logged-in user as returned by the backend.
 * Matches the UserResponse Pydantic schema in backend/app/schemas/user.py.
 */
export interface User {
  id: number;
  email: string;
  created_at: string; // ISO 8601 datetime string from the backend
}
