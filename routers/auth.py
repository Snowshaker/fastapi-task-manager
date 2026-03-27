from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

import database, schemas, crud, security
from config import settings                         

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserOut)
async def register(user: schemas.UserCreate, db: AsyncSession = Depends(database.get_db)):
  db_user = await crud.get_user_by_username(db, username=user.username)
  if db_user:
    raise HTTPException(status_code=400, detail="Имя пользователя уже занято")
  return await crud.create_user(db=db, user=user)


@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
  form_data: OAuth2PasswordRequestForm = Depends(),
  db: AsyncSession = Depends(database.get_db)
):
  user = await crud.get_user_by_username(db, form_data.username)
  if not user or not security.verify_password(form_data.password, user.hashed_password):
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Неверное имя пользователя или пароль",
      headers={"WWW-Authenticate": "Bearer"},
    )

                                                                      
  access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

  access_token = security.create_access_token(
    data={"sub": user.username},
    expires_delta=access_token_expires
  )
  return {"access_token": access_token, "token_type": "bearer"}