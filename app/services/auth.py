from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user import UserRepository
from app.schemas.user import UserCreate
from app.core.security import get_password_hash, verify_password, create_access_token

class AuthService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def register(self, user_in:UserCreate):
        existing_user = await self.repo.get_user_by_email(user_in.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

        user_data = {
            "email": user_in.email,
            "hashed_password": get_password_hash(user_in.password),
            "role": "user",
            "is_active": True
        }
        return await self.repo.create_user(user_data)


    async def authenticate(self, email: str, password: str):
        user = await self.repo.get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email")
        if not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid password")
        return user

    def create_access_token(self, user) -> str:
        return create_access_token({"sub": user.email, "role": user.role})