from fastapi import APIRouter, status
from sqlalchemy import select

from fastapi import HTTPException

from app.dependencies import CurrentUser, DbSession
from app.models import UserModel
from app.schemas import UserCreate, UserRead
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(data: UserCreate, db: DbSession):
    """Register a new user (public endpoint, password is stored hashed)."""
    email = data.email.lower()
    existing = db.scalar(select(UserModel).where(UserModel.email == email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user = UserModel(email=email, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# IMPORTANT: "/me" must be declared BEFORE any "/{user_id}" route,
# otherwise FastAPI would try to read "me" as an id.
@router.get("/me", response_model=UserRead)
def read_me(current_user: CurrentUser):
    """Return the logged-in user."""
    return current_user


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(db: DbSession, current_user: CurrentUser):
    """Delete the logged-in user's account and all their tasks."""
    db.delete(current_user)
    db.commit()