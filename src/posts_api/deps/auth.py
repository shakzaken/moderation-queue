from fastapi import Depends, HTTPException, status, Request
from jose import jwt, JWTError
from src.posts_api.repositories.users_repository import UsersRepository
from src.posts_api.deps.deps import get_users_repository

SECRET_KEY = "your_secret_key_here"  # Use the same key as in AuthService
ALGORITHM = "HS256"

async def get_current_user(request: Request, users_repository: UsersRepository = Depends(get_users_repository)):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing token")
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = await users_repository.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
