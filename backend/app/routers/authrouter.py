# routers/auth_router.py
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from bson import ObjectId

from app.models import create_user, get_user_by_email
from app.schemas import UserCreate, UserOut, Token
from app.auth import create_access_token, authenticate_user, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/register", response_model=UserOut)
async def register(user_in: UserCreate):

    existing = await get_user_by_email(user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_doc = await create_user(user_in.name, user_in.email, user_in.password)
    return UserOut(id=str(user_doc["_id"]), name=user_doc["name"], email=user_doc["email"])


@router.post("/login", response_model=Token)
async def login(login_req: LoginRequest):

    user = await authenticate_user(login_req.email, login_req.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = create_access_token(data={"sub": str(user["_id"])})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserOut)
async def get_current_user_info(current_user=Depends(get_current_user)):

    return UserOut(
        id=str(current_user["_id"]),
        name=current_user["name"],
        email=current_user["email"],
    )


@router.get("/protected")
async def protected_route(current_user=Depends(get_current_user)):

    return {"message": f"Hello {current_user['name']}, you accessed a protected route!"}
