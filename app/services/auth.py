from app.core.exceptions import EmailAlreadyExists, InvalidCredentials
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def register(self, data: UserCreate) -> User:
        if await self.user_repo.get_by_email(data.email):
            raise EmailAlreadyExists()
        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            role=data.role.value,
        )
        return await self.user_repo.create(user)

    async def login(self, email: str, password: str) -> TokenResponse:
        user = await self.user_repo.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentials()
        return TokenResponse(access_token=create_access_token(user.id))
