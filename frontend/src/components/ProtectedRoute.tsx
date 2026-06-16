/**
 * ProtectedRoute.tsx — Redirects unauthenticated users to /login.
 *
 * Wrap any route with <ProtectedRoute> to require authentication.
 * If the user is not logged in, they are redirected automatically.
 *
 * Usage in App.tsx:
 *   <Route path="/" element={<ProtectedRoute><HomePage /></ProtectedRoute>} />
 */

import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

interface Props {
  children: React.ReactNode;
}

export default function ProtectedRoute({ children }: Props) {
  const { user, loading } = useAuth();

  // While we're checking the session (on first load), show nothing to avoid
  // a flash of the login page before the cookie check finishes.
  if (loading) return null;

  // If no user, redirect to login. `replace` avoids adding /login to browser history,
  // so the back button doesn't return here after a successful login.
  if (!user) return <Navigate to="/login" replace />;

  return <>{children}</>;
}
