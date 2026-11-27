import hashlib
import secrets
import hmac
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.models import AppUser


def _hash_password(password: str) -> str:
    """Simple SHA-256 password hashing with a random salt."""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}:{hashed}"


def _verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against its stored hash."""
    try:
        salt, hashed = stored_hash.split(":", 1)
        expected = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
        return hmac.compare_digest(expected, hashed)
    except Exception:
        return False


def _generate_token() -> str:
    """Generate a simple session token."""
    return secrets.token_hex(32)


async def signup_user(db: AsyncSession, first_name: str, last_name: str,
                      email: str, password: str, phone: str = None) -> AppUser:
    """Create a new app user. Raises ValueError if email already exists."""
    # Check if email already registered
    result = await db.execute(select(AppUser).where(AppUser.email == email))
    existing = result.scalar_one_or_none()
    if existing:
        raise ValueError("Email already registered")

    hashed_pw = _hash_password(password)
    user = AppUser(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        hashed_password=hashed_pw,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def login_user(db: AsyncSession, email: str, password: str) -> AppUser:
    """Authenticate user. Raises ValueError on bad credentials."""
    result = await db.execute(select(AppUser).where(AppUser.email == email))
    user = result.scalar_one_or_none()

    if not user or not _verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")

    if not user.is_active:
        raise ValueError("Account is deactivated")

    return user
