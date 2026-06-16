/**
 * FolderPage.tsx — Detail view for a single experience folder.
 *
 * Reached by clicking a folder on the home page (URL: /folders/:folderId).
 * Supports full entry CRUD: create, read, edit (inline), and delete.
 *
 * Key patterns:
 * - useParams() reads the folder ID from the URL
 * - Promise.all loads folder info and entries in parallel on mount
 * - editingId/editingContent/editingDate track which entry is being edited
 * - window.confirm() shows a native browser confirmation before deleting
 * - Each entry has an optional `date` field for logging delayed entries
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import type { Folder } from '../types/folder';
import type { Entry } from '../types/entry';

// Returns today's date as a YYYY-MM-DD string, which is what HTML date inputs expect.
function todayString(): string {
  return new Date().toISOString().split('T')[0];
}

export default function FolderPage() {
  // useParams reads the :folderId segment from the URL (e.g. /folders/3 → "3")
  const { folderId } = useParams<{ folderId: string }>();
  const { user, setUser } = useAuth();
  const navigate = useNavigate();

  // URL params are always strings, so we convert to a number before using in API calls
  const id = parseInt(folderId ?? '0');

  const [folder, setFolder] = useState<Folder | null>(null);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Create form state
  const [newContent, setNewContent] = useState('');
  const [newDate, setNewDate] = useState(todayString());

  // Edit mode state — only one entry can be in edit mode at a time
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editingContent, setEditingContent] = useState('');
  const [editingDate, setEditingDate] = useState('');

  // Fetch both the folder details and its entries when the page loads.
  // Promise.all fires both requests at the same time instead of waiting for
  // the first to finish before starting the second — cuts load time roughly in half.
  useEffect(() => {
    Promise.all([
      fetch(`/api/folders/${id}`, { credentials: 'include' }).then(r => r.json()),
      fetch(`/api/folders/${id}/entries`, { credentials: 'include' }).then(r => r.json()),
    ])
      .then(([folderData, entriesData]) => {
        setFolder(folderData);
        setEntries(entriesData);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to load folder.');
        setLoading(false);
      });
  }, [id]);

  async function handleLogout() {
    await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' });
    setUser(null);
    navigate('/login');
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!newContent.trim()) return;

    const res = await fetch(`/api/folders/${id}/entries`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: newContent.trim(), date: newDate || null }),
      credentials: 'include',
    });

    if (res.ok) {
      const entry: Entry = await res.json();
      // Prepend so the newest entry appears at the top without re-fetching
      setEntries(prev => [entry, ...prev]);
      setNewContent('');
      setNewDate(todayString());
      setError('');
    } else {
      setError('Failed to create entry.');
    }
  }

  function startEditing(entry: Entry) {
    setEditingId(entry.id);
    setEditingContent(entry.content);
    // Pre-fill with the entry's existing date, or today if none was set
    setEditingDate(entry.date ?? todayString());
  }

  function cancelEditing() {
    setEditingId(null);
    setEditingContent('');
    setEditingDate('');
  }

  async function handleEdit(entryId: number) {
    if (!editingContent.trim()) return;

    const res = await fetch(`/api/folders/${id}/entries/${entryId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: editingContent.trim(), date: editingDate || null }),
      credentials: 'include',
    });

    if (res.ok) {
      const updated: Entry = await res.json();
      // Replace just the edited entry in the list — no need to re-fetch all entries
      setEntries(prev => prev.map(e => (e.id === entryId ? updated : e)));
      cancelEditing();
      setError('');
    } else {
      setError('Failed to save entry.');
    }
  }

  async function handleDelete(entryId: number) {
    // window.confirm shows a native browser dialog. If the user clicks Cancel,
    // confirm() returns false and we bail out before making any API call.
    if (!window.confirm('Delete this entry?')) return;

    const res = await fetch(`/api/folders/${id}/entries/${entryId}`, {
      method: 'DELETE',
      credentials: 'include',
    });

    if (res.ok) {
      setEntries(prev => prev.filter(e => e.id !== entryId));
      setError('');
    } else {
      setError('Failed to delete entry.');
    }
  }

  // Format a date string for display. Handles two formats:
  // - YYYY-MM-DD (entry.date): parsed by parts into local time to avoid UTC midnight
  //   shifting the date back a day in negative-offset timezones (e.g. EST = UTC-5).
  // - Full ISO 8601 (created_at): parsed normally since it includes timezone info.
  function formatDate(dateString: string): string {
    const options: Intl.DateTimeFormatOptions = { month: 'short', day: 'numeric', year: 'numeric' };
    if (dateString.includes('T')) {
      return new Date(dateString).toLocaleDateString('en-US', options);
    }
    const [year, month, day] = dateString.split('-').map(Number);
    return new Date(year, month - 1, day).toLocaleDateString('en-US', options);
  }

  if (loading) return <p style={{ padding: '2rem', opacity: 0.6 }}>Loading...</p>;

  return (
    <div style={{ maxWidth: '640px', margin: '0 auto', padding: '2rem' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <button
          onClick={() => navigate('/')}
          style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, color: 'var(--accent)', fontSize: '1rem' }}
        >
          ← My Folders
        </button>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <span style={{ color: 'var(--text)', opacity: 0.7, fontSize: '0.9rem' }}>{user?.email}</span>
          <button onClick={handleLogout}>Log out</button>
        </div>
      </div>

      <h2 style={{ marginBottom: '1.5rem' }}>{folder?.title}</h2>

      {/* Error message */}
      {error && <p style={{ color: 'red', marginBottom: '1rem' }}>{error}</p>}

      {/* Create entry form */}
      <div style={{ marginBottom: '2rem' }}>
        <h3 style={{ marginBottom: '0.5rem' }}>New Entry</h3>
        <form onSubmit={handleCreate}>
          <textarea
            placeholder="What did you work on?"
            value={newContent}
            onChange={e => setNewContent(e.target.value)}
            rows={4}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border)',
              borderRadius: '4px',
              background: 'var(--bg)',
              color: 'var(--text)',
              fontSize: '1rem',
              resize: 'vertical',
              boxSizing: 'border-box',
              marginBottom: '0.5rem',
            }}
          />
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
            <label style={{ fontSize: '0.9rem', opacity: 0.7 }}>Date:</label>
            {/* type="date" gives a native date picker. Value must be YYYY-MM-DD. */}
            <input
              type="date"
              value={newDate}
              onChange={e => setNewDate(e.target.value)}
              style={{
                padding: '0.25rem 0.5rem',
                border: '1px solid var(--border)',
                borderRadius: '4px',
                background: 'var(--bg)',
                color: 'var(--text)',
                fontSize: '0.9rem',
              }}
            />
          </div>
          <button type="submit" disabled={!newContent.trim()}>+ Add Entry</button>
        </form>
      </div>

      {/* Entry list */}
      {entries.length === 0 ? (
        <p style={{ opacity: 0.6 }}>No entries yet. Write your first one above.</p>
      ) : (
        <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
          {entries.map(entry => (
            <li
              key={entry.id}
              style={{
                padding: '1rem',
                marginBottom: '0.75rem',
                border: '1px solid var(--border)',
                borderRadius: '6px',
                background: 'var(--bg)',
              }}
            >
              {editingId === entry.id ? (
                // Edit mode — replaces the content display with an editable textarea
                <>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <label style={{ fontSize: '0.85rem', opacity: 0.7 }}>Date:</label>
                      <input
                        type="date"
                        value={editingDate}
                        onChange={e => setEditingDate(e.target.value)}
                        style={{
                          padding: '0.2rem 0.4rem',
                          border: '1px solid var(--accent)',
                          borderRadius: '4px',
                          background: 'var(--bg)',
                          color: 'var(--text)',
                          fontSize: '0.85rem',
                        }}
                      />
                    </div>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                      <button onClick={() => handleEdit(entry.id)}>Save</button>
                      <button onClick={cancelEditing}>Cancel</button>
                    </div>
                  </div>
                  <textarea
                    value={editingContent}
                    onChange={e => setEditingContent(e.target.value)}
                    onKeyDown={e => { if (e.key === 'Escape') cancelEditing(); }}
                    autoFocus
                    rows={4}
                    style={{
                      width: '100%',
                      padding: '0.5rem',
                      border: '1px solid var(--accent)',
                      borderRadius: '4px',
                      background: 'var(--bg)',
                      color: 'var(--text)',
                      fontSize: '1rem',
                      resize: 'vertical',
                      boxSizing: 'border-box',
                    }}
                  />
                </>
              ) : (
                // Display mode
                <>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                    {/* Show the work date if set, otherwise fall back to when the entry was written */}
                    <span style={{ fontSize: '0.85rem', opacity: 0.6 }}>
                      {entry.date ? formatDate(entry.date) : formatDate(entry.created_at)}
                    </span>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                      <button onClick={() => startEditing(entry)}>Edit</button>
                      <button
                        onClick={() => handleDelete(entry.id)}
                        style={{ color: 'red', borderColor: 'red', background: 'transparent', fontSize: '0.8rem' }}
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                  {/* pre-wrap preserves line breaks the user typed in their entry */}
                  <p style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{entry.content}</p>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
