from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.schemas.auth_schema import SignupRequest, LoginRequest, AuthResponse
from app.services.auth_service import signup_user, login_user, _generate_token

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/signup", response_model=AuthResponse)
async def signup(request: SignupRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    try:
        user = await signup_user(
            db=db,
            first_name=request.first_name,
            last_name=request.last_name,
            email=request.email,
            password=request.password,
            phone=request.phone,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    token = _generate_token()
    return AuthResponse(
        id=user.id,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        phone=user.phone,
        token=token,
    )


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login with email and password."""
    try:
        user = await login_user(db=db, email=request.email, password=request.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

    token = _generate_token()
    return AuthResponse(
        id=user.id,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        phone=user.phone,
        token=token,
    )


@router.post("/logout")
async def logout(response: Response):
    """Logout - clears session (token managed client-side via localStorage)."""
    return {"message": "Logged out successfully"}
