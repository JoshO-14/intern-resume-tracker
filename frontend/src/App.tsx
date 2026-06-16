/**
 * App.tsx — Root component that defines routing and layout.
 *
 * BrowserRouter enables URL-based navigation (e.g., /login, /register).
 * Routes maps URL paths to page components.
 * AuthProvider wraps everything so auth state is available to all pages.
 */

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import HomePage from './pages/HomePage';
import FolderPage from './pages/FolderPage';

// App is split into two components so BrowserRouter is available
// to both AuthProvider (for future redirects) and the Routes below.
function AppRoutes() {
  return (
    <Routes>
      {/* Public routes — accessible without logging in */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Protected routes — redirect to /login if not authenticated */}
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <HomePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/folders/:folderId"
        element={
          <ProtectedRoute>
            <FolderPage />
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      {/* AuthProvider must wrap AppRoutes so useAuth() works inside every page */}
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
