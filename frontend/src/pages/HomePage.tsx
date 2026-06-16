/**
 * HomePage.tsx — The main dashboard shown after login.
 *
 * Displays the user's experience folders and lets them create, rename,
 * and delete folders. All data is fetched from the backend API and
 * persists in PostgreSQL across page refreshes and server restarts.
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import type { Folder } from '../types/folder';

export default function HomePage() {
  const { user, setUser } = useAuth();
  const navigate = useNavigate();

  const [folders, setFolders] = useState<Folder[]>([]);
  const [loading, setLoading] = useState(true);
  const [newTitle, setNewTitle] = useState('');
  // editingId tracks which folder row is currently in rename mode (null = none)
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editingTitle, setEditingTitle] = useState('');
  const [error, setError] = useState('');

  // Fetch all folders belonging to the logged-in user when the page loads.
  // The auth cookie is sent automatically by the browser (credentials: 'include').
  useEffect(() => {
    fetch('/api/folders', { credentials: 'include' })
      .then(res => res.json())
      .then(data => {
        setFolders(data);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to load folders.');
        setLoading(false);
      });
  }, []);

  async function handleLogout() {
    await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' });
    setUser(null);
    navigate('/login');
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!newTitle.trim()) return;

    const res = await fetch('/api/folders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: newTitle.trim() }),
      credentials: 'include',
    });

    if (res.ok) {
      const folder: Folder = await res.json();
      // Prepend so the newest folder appears at the top — matches backend order_by desc
      setFolders(prev => [folder, ...prev]);
      setNewTitle('');
      setError('');
    } else {
      setError('Failed to create folder.');
    }
  }

  async function handleRename(id: number) {
    if (!editingTitle.trim()) return;

    const res = await fetch(`/api/folders/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: editingTitle.trim() }),
      credentials: 'include',
    });

    if (res.ok) {
      const updated: Folder = await res.json();
      setFolders(prev => prev.map(f => (f.id === id ? updated : f)));
      setEditingId(null);
      setEditingTitle('');
      setError('');
    } else {
      setError('Failed to rename folder.');
    }
  }

  async function handleDelete(id: number) {
    // Confirm before deleting — folders take all their entries with them (CASCADE).
    if (!window.confirm('Delete this folder and all its entries?')) return;

    const res = await fetch(`/api/folders/${id}`, {
      method: 'DELETE',
      credentials: 'include',
    });

    if (res.ok) {
      setFolders(prev => prev.filter(f => f.id !== id));
      setError('');
    } else {
      setError('Failed to delete folder.');
    }
  }

  function startEditing(folder: Folder) {
    setEditingId(folder.id);
    setEditingTitle(folder.title);
  }

  function cancelEditing() {
    setEditingId(null);
    setEditingTitle('');
  }

  return (
    <div style={{ maxWidth: '640px', margin: '0 auto', padding: '2rem' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ margin: 0 }}>Internship Tracker</h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <span style={{ color: 'var(--text)', opacity: 0.7, fontSize: '0.9rem' }}>{user?.email}</span>
          <button onClick={handleLogout}>Log out</button>
        </div>
      </div>

      <h2 style={{ marginBottom: '1rem' }}>My Folders</h2>

      {/* Error message */}
      {error && (
        <p style={{ color: 'red', marginBottom: '1rem' }}>{error}</p>
      )}

      {/* Create folder form */}
      <form
        onSubmit={handleCreate}
        style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem' }}
      >
        <input
          type="text"
          placeholder="Folder name (e.g. Google SWE Intern 2026)"
          value={newTitle}
          onChange={e => setNewTitle(e.target.value)}
          style={{
            flex: 1,
            padding: '0.5rem 0.75rem',
            border: '1px solid var(--border)',
            borderRadius: '4px',
            background: 'var(--bg)',
            color: 'var(--text)',
            fontSize: '1rem',
          }}
        />
        <button type="submit" disabled={!newTitle.trim()}>
          + Add
        </button>
      </form>

      {/* Folder list */}
      {loading ? (
        <p style={{ opacity: 0.6 }}>Loading...</p>
      ) : folders.length === 0 ? (
        <p style={{ opacity: 0.6 }}>No folders yet. Create one above.</p>
      ) : (
        <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
          {folders.map(folder => (
            <li
              key={folder.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                padding: '0.75rem 1rem',
                marginBottom: '0.5rem',
                border: '1px solid var(--border)',
                borderRadius: '6px',
                background: 'var(--bg)',
              }}
            >
              {editingId === folder.id ? (
                // Rename mode — inline input replaces the folder title
                <>
                  <input
                    type="text"
                    value={editingTitle}
                    onChange={e => setEditingTitle(e.target.value)}
                    onKeyDown={e => {
                      if (e.key === 'Enter') handleRename(folder.id);
                      if (e.key === 'Escape') cancelEditing();
                    }}
                    autoFocus
                    style={{
                      flex: 1,
                      padding: '0.25rem 0.5rem',
                      border: '1px solid var(--accent)',
                      borderRadius: '4px',
                      background: 'var(--bg)',
                      color: 'var(--text)',
                      fontSize: '1rem',
                    }}
                  />
                  <button onClick={() => handleRename(folder.id)}>Save</button>
                  <button onClick={cancelEditing}>Cancel</button>
                </>
              ) : (
                // Display mode — title is clickable and navigates into the folder
                <>
                  <span
                    onClick={() => navigate(`/folders/${folder.id}`)}
                    style={{ flex: 1, cursor: 'pointer', color: 'var(--accent)' }}
                  >
                    {folder.title}
                  </span>
                  <button onClick={() => startEditing(folder)}>Rename</button>
                  <button
                    onClick={() => handleDelete(folder.id)}
                    style={{ color: 'red', borderColor: 'red', background: 'transparent' }}
                  >
                    Delete
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
