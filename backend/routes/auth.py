from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from schemas.auth import UserRegisterRequest, UserLoginRequest, TokenResponse, UserOut
from utils.validation import validate_email_format, validate_password_strength
from utils.security import hash_password, verify_password, create_access_token, decode_access_token
from db.users import get_user_by_email, get_user_by_id, create_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    user_id: str = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload.")

    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User account not found.")

    return user

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(req: UserRegisterRequest):
    if len(req.name.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name must be at least 2 non-whitespace characters."
        )

    # 1. Email format validation
    try:
        validate_email_format(req.email)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))

    # 2. Password strength validation
    try:
        validate_password_strength(req.password)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))

    # 3. Check if email already registered
    existing_user = get_user_by_email(req.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    # 4. Hash password and save user
    hashed_pwd = hash_password(req.password)
    new_user = create_user(name=req.name, email=req.email, hashed_password=hashed_pwd)

    # 5. Create JWT Access Token
    access_token = create_access_token(data={"sub": new_user["id"], "email": new_user["email"]})

    user_out = UserOut(
        id=new_user["id"],
        name=new_user["name"],
        email=new_user["email"],
        created_at=new_user["created_at"]
    )

    return TokenResponse(access_token=access_token, token_type="bearer", user=user_out)

@router.post("/login", response_model=TokenResponse)
def login(req: UserLoginRequest):
    # Basic input check
    if not req.email or not req.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required."
        )

    # 1. Fetch user by email
    user = get_user_by_email(req.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    # 2. Verify password hash
    if not verify_password(req.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    # 3. Create JWT Access Token
    access_token = create_access_token(data={"sub": user["id"], "email": user["email"]})

    user_out = UserOut(
        id=user["id"],
        name=user["name"],
        email=user["email"],
        created_at=user["created_at"]
    )

    return TokenResponse(access_token=access_token, token_type="bearer", user=user_out)

@router.get("/me", response_model=UserOut)
def me(current_user: dict = Depends(get_current_user)):
    return UserOut(
        id=current_user["id"],
        name=current_user["name"],
        email=current_user["email"],
        created_at=current_user["created_at"]
    )
