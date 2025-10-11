import pytest
from backend.utils.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user
)
from backend.models.user import User, UserRole
from jose import jwt
from datetime import timedelta
import os


class TestPasswordHashing:
    def test_password_hash_and_verify(self):
        password = "test_password123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert verify_password(password, hashed)
    
    def test_wrong_password_fails(self):
        password = "test_password123"
        wrong_password = "wrong_password"
        hashed = get_password_hash(password)
        
        assert not verify_password(wrong_password, hashed)


class TestJWTTokens:
    def test_create_access_token(self):
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        
        secret_key = os.getenv("SESSION_SECRET", "your-secret-key-change-in-production")
        decoded = jwt.decode(token, secret_key, algorithms=["HS256"])
        
        assert decoded["sub"] == "testuser"
        assert "exp" in decoded
    
    def test_create_access_token_with_expiration(self):
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta)
        
        secret_key = os.getenv("SESSION_SECRET", "your-secret-key-change-in-production")
        decoded = jwt.decode(token, secret_key, algorithms=["HS256"])
        
        assert decoded["sub"] == "testuser"
        assert "exp" in decoded


@pytest.mark.asyncio
class TestGetCurrentUser:
    async def test_get_current_user_valid_token(self, db, admin_user, admin_token):
        user = await get_current_user(token=admin_token, db=db)
        
        assert user.id == admin_user.id
        assert user.username == admin_user.username
    
    async def test_get_current_user_invalid_token(self, db):
        with pytest.raises(Exception):
            await get_current_user(token="invalid_token", db=db)
    
    async def test_get_current_user_nonexistent_user(self, db):
        token = create_access_token(data={"sub": "nonexistent_user"})
        
        with pytest.raises(Exception):
            await get_current_user(token=token, db=db)
