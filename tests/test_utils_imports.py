from backend.models.user import User
from backend.utils import get_current_user, get_password_hash


def test_model_and_auth_exports_can_be_imported_together() -> None:
    assert User.__name__ == "User"
    assert callable(get_password_hash)
    assert callable(get_current_user)
