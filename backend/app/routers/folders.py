"""
routers/folders.py — CRUD endpoints for experience folders.

All routes require authentication. The two dependencies used on every route are:
  - get_db: opens a SQLAlchemy database session for this request, then closes it when done
  - get_current_user: reads the JWT from the httpOnly cookie, verifies it, and returns
    the logged-in User object — or raises 401 if the token is missing or expired

Ownership pattern used throughout:
  Queries filter on BOTH id AND user_id. If a user requests folder 5 but folder 5
  belongs to a different user, the query returns nothing and we raise 404 — not 403.
  Returning 403 would confirm that folder 5 exists, which is a privacy leak.
  404 reveals nothing about other users' data.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.folder import Folder
from app.schemas.folder import FolderCreate, FolderUpdate, FolderResponse

router = APIRouter(prefix="/folders", tags=["folders"])


@router.post("/", response_model=FolderResponse, status_code=status.HTTP_201_CREATED)
def create_folder(
    data: FolderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new experience folder for the current user.

    Steps:
    1. Build a Folder object with the request data + the authenticated user's id.
    2. Add it to the session (staged, not yet written to DB).
    3. Commit — writes the INSERT to PostgreSQL permanently.
    4. Refresh — reloads the row from DB so auto-generated fields like id and
       created_at are populated on the Python object before we return it.
    """
    folder = Folder(
        user_id=current_user.id,
        title=data.title,
        description=data.description,
    )
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return folder


@router.get("/", response_model=list[FolderResponse])
def list_folders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return all folders belonging to the current user, newest first.

    Filtering by user_id ensures users only ever see their own folders —
    no matter how many other users' folders exist in the database.
    """
    return (
        db.query(Folder)
        .filter(Folder.user_id == current_user.id)
        .order_by(Folder.created_at.desc())
        .all()
    )


@router.get("/{folder_id}", response_model=FolderResponse)
def get_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return a single folder by ID.

    Filtering on both id and user_id in one query is more secure than fetching
    the folder first and checking ownership second — it avoids a window where
    sensitive data could be accidentally returned before the check runs.
    """
    folder = (
        db.query(Folder)
        .filter(Folder.id == folder_id, Folder.user_id == current_user.id)
        .first()
    )
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found.")
    return folder


@router.patch("/{folder_id}", response_model=FolderResponse)
def update_folder(
    folder_id: int,
    data: FolderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update a folder's title or description.

    Uses PATCH (not PUT) — only the fields included in the request body are changed.
    The `if data.field is not None` checks implement this: if the client didn't send
    a title, data.title is None and we leave the existing title untouched.

    SQLAlchemy tracks which attributes changed on the object. When we call commit(),
    it only writes an UPDATE for the columns that actually changed.
    """
    folder = (
        db.query(Folder)
        .filter(Folder.id == folder_id, Folder.user_id == current_user.id)
        .first()
    )
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found.")

    if data.title is not None:
        folder.title = data.title
    if data.description is not None:
        folder.description = data.description

    db.commit()
    db.refresh(folder)
    return folder


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a folder and all its entries.

    HTTP 204 No Content is the correct status for a successful DELETE —
    there's nothing to return once the resource is gone.

    Entries are deleted automatically because of the ondelete="CASCADE" setting
    on Entry.folder_id in the database schema. PostgreSQL handles the cleanup
    without us writing any extra code.
    """
    folder = (
        db.query(Folder)
        .filter(Folder.id == folder_id, Folder.user_id == current_user.id)
        .first()
    )
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found.")

    db.delete(folder)
    db.commit()
