/**
 * AuthContext.tsx — Global authentication state for the React app.
 *
 * React Context lets us share data (like the logged-in user) across all
 * components without passing it down manually through props at every level.
 *
 * How it works:
 *  1. AuthProvider wraps the entire app and holds the `user` state.
 *  2. Any component can call `useAuth()` to read the user or trigger login/logout.
 *  3. On app load, we call GET /api/auth/me to restore session from the cookie.
 */

import { createContext, useContext, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import type { User } from '../types/auth';

interface AuthContextValue {
  user: User | null;       // null means not logged in
  loading: boolean;        // true while we're checking the session on startup
  setUser: (user: User | null) => void;
}

// Create the context with a default value of null — components must be inside
// AuthProvider to get real values (we check for null in useAuth below).
const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // On app load, ask the backend "who am I?" using the cookie stored in the browser.
    // If the cookie is valid, the backend returns the user and we restore the session.
    // If the cookie is missing or expired, we get a 401 and leave user as null.
    fetch('/api/auth/me')
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => setUser(data))
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

/**
 * Custom hook for consuming auth state in any component.
 * Throws a clear error if used outside of AuthProvider — helps catch mistakes early.
 */
export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used inside <AuthProvider>');
  }
  return context;
}
