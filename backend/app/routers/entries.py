"""
routers/entries.py — CRUD endpoints for progress entries within a folder.

Why are entries nested under folders in the URL (/api/folders/{folder_id}/entries)?
  The URL structure reflects the data relationship: an entry only makes sense
  inside a folder. This makes it clear in every request which folder the entry
  belongs to, and lets us verify folder ownership before touching any entry.

Security model:
  Every route calls _get_owned_folder() first. If the folder doesn't exist or
  belongs to a different user, the request is rejected with 404 before we ever
  look at entries. This means a user cannot access another user's entries even
  if they know the entry's ID.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.folder import Folder
from app.models.entry import Entry
from app.schemas.entry import EntryCreate, EntryUpdate, EntryResponse

router = APIRouter(prefix="/folders", tags=["entries"])


def _get_owned_folder(folder_id: int, user_id: int, db: Session) -> Folder:
    """
    Fetch a folder by ID and verify it belongs to the given user.

    This is a private helper (prefixed with _) used by every entry route.
    Extracting it avoids repeating the same ownership check in 5 places.
    If the folder doesn't exist or belongs to someone else, it raises 404.
    """
    folder = (
        db.query(Folder)
        .filter(Folder.id == folder_id, Folder.user_id == user_id)
        .first()
    )
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found.")
    return folder


@router.post("/{folder_id}/entries", response_model=EntryResponse, status_code=status.HTTP_201_CREATED)
def create_entry(
    folder_id: int,
    data: EntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new progress entry inside the specified folder.

    We verify folder ownership first — if the folder doesn't belong to this user,
    we stop here and return 404. Only then do we create the entry.
    user_id is stored directly on the entry (not just on the folder) so future
    queries can scope entries to a user without always joining through folders.
    The optional `date` field lets users log entries for a past date.
    """
    _get_owned_folder(folder_id, current_user.id, db)

    entry = Entry(
        folder_id=folder_id,
        user_id=current_user.id,
        content=data.content,
        date=data.date,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/{folder_id}/entries", response_model=list[EntryResponse])
def list_entries(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return all entries for the specified folder, newest first.

    Folder ownership is verified before listing — a user cannot list entries
    from a folder they don't own, even if they know the folder's ID.
    """
    _get_owned_folder(folder_id, current_user.id, db)

    return (
        db.query(Entry)
        .filter(Entry.folder_id == folder_id, Entry.user_id == current_user.id)
        .order_by(Entry.created_at.desc())
        .all()
    )


@router.get("/{folder_id}/entries/{entry_id}", response_model=EntryResponse)
def get_entry(
    folder_id: int,
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return a single entry by ID, after verifying folder ownership."""
    _get_owned_folder(folder_id, current_user.id, db)

    entry = (
        db.query(Entry)
        .filter(
            Entry.id == entry_id,
            Entry.folder_id == folder_id,
            Entry.user_id == current_user.id,
        )
        .first()
    )
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found.")
    return entry


@router.patch("/{folder_id}/entries/{entry_id}", response_model=EntryResponse)
def update_entry(
    folder_id: int,
    entry_id: int,
    data: EntryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update an entry's content and/or date.

    This is a PATCH — only fields provided in the request are updated.
    The `if data.field is not None` checks ensure we only overwrite values
    the client explicitly sent; omitted fields remain unchanged in the database.
    """
    _get_owned_folder(folder_id, current_user.id, db)

    entry = (
        db.query(Entry)
        .filter(
            Entry.id == entry_id,
            Entry.folder_id == folder_id,
            Entry.user_id == current_user.id,
        )
        .first()
    )
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found.")

    if data.content is not None:
        entry.content = data.content
    if data.date is not None:
        entry.date = data.date

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{folder_id}/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    folder_id: int,
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a single entry. Returns 204 No Content on success."""
    _get_owned_folder(folder_id, current_user.id, db)

    entry = (
        db.query(Entry)
        .filter(
            Entry.id == entry_id,
            Entry.folder_id == folder_id,
            Entry.user_id == current_user.id,
        )
        .first()
    )
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found.")

    db.delete(entry)
    db.commit()
