import os
from pathlib import Path
from typing import Literal, cast


def read_app_version() -> str:
    version_path = Path(__file__).resolve().parents[3] / "VERSION"

    if version_path.exists():
        return version_path.read_text(encoding="utf-8").strip()

    return os.getenv("APP_VERSION", "0.0.0")


def read_config_value(name: str) -> str:
    file_path = os.getenv(f"{name}_FILE", "").strip()
    if file_path:
        try:
            return Path(file_path).read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise RuntimeError(f"Unable to read {name} from {name}_FILE path: {file_path}") from exc

    return os.getenv(name, "").strip()


def require_jwt_secret_key() -> str:
    value = read_config_value("JWT_SECRET_KEY")
    if not value:
        raise RuntimeError("JWT_SECRET_KEY is required.")
    if value == "change-me-in-production":
        raise RuntimeError("JWT_SECRET_KEY must not use the insecure placeholder value.")
    if len(value) < 32:
        raise RuntimeError("JWT_SECRET_KEY must be at least 32 characters long.")
    return value


DATABASE_URL = read_config_value("DATABASE_URL") or None
APP_VERSION = read_app_version()
JWT_SECRET_KEY = require_jwt_secret_key()
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
AUTH_COOKIE_NAME = os.getenv("AUTH_COOKIE_NAME", "nexus_access_token")
AUTH_COOKIE_SECURE = os.getenv("AUTH_COOKIE_SECURE", "false").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
AUTH_COOKIE_SAMESITE = cast(
    Literal["lax", "strict", "none"],
    (
        os.getenv("AUTH_COOKIE_SAMESITE", "lax").strip().lower()
        if os.getenv("AUTH_COOKIE_SAMESITE", "lax").strip().lower() in {"lax", "strict", "none"}
        else "lax"
    ),
)

TENANT_ADMINS_GROUP_NAME = "Tenant Admins"
TENANT_USERS_GROUP_NAME = "Tenant Users"
ROOT_TENANT_ID = "00000000000000000000000000"
GLOBAL_TENANT_NAME = "Global Tenant"
ROOT_TENANT_NAME = GLOBAL_TENANT_NAME
