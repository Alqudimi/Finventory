import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from backend.main import app
from backend.utils.database import Base, get_db
from backend.models.user import User, UserRole
from backend.utils.auth import get_password_hash, create_access_token
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db):
    user = User(
        username="admin_test",
        email="admin@test.com",
        full_name="Admin Test",
        role=UserRole.ADMIN,
        hashed_password=get_password_hash("admin123")
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def accountant_user(db):
    user = User(
        username="accountant_test",
        email="accountant@test.com",
        full_name="Accountant Test",
        role=UserRole.ACCOUNTANT,
        hashed_password=get_password_hash("accountant123")
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def inventory_user(db):
    user = User(
        username="inventory_test",
        email="inventory@test.com",
        full_name="Inventory Test",
        role=UserRole.INVENTORY_MANAGER,
        hashed_password=get_password_hash("inventory123")
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def admin_token(admin_user):
    return create_access_token(data={"sub": admin_user.username})


@pytest.fixture
def accountant_token(accountant_user):
    return create_access_token(data={"sub": accountant_user.username})


@pytest.fixture
def inventory_token(inventory_user):
    return create_access_token(data={"sub": inventory_user.username})


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def accountant_headers(accountant_token):
    return {"Authorization": f"Bearer {accountant_token}"}


@pytest.fixture
def inventory_headers(inventory_token):
    return {"Authorization": f"Bearer {inventory_token}"}
