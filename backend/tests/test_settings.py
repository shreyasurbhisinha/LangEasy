import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_wildcard_cors_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(cors_origins="*")
