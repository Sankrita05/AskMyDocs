from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from schema import UserCreate, TokenResponse
from auth.model import User
from auth.security import get_password_hash, create_access_token
from auth.security import authenticate_user, get_user_by_username
from db.session import get_db
from logger import logger

router = APIRouter()

@router.post("/register", summary="Register a new user")
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = get_user_by_username(db, user.username)
    if existing_user:
        logger.info(f"User '{user.username}' already exists.")
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_pw = get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    logger.info(f"User registered: {user.username}")
    return {"msg": "User registered successfully"}

@router.post("/login", response_model=TokenResponse, summary="Login a user")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        logger.warning(f"Failed login for: {form_data.username}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token(data={"sub": user.username})
    logger.info(f"Login successful for: {form_data.username}")
    return {"access_token": token, "token_type": "bearer"}
