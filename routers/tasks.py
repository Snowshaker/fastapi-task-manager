from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from fastapi_cache.decorator import cache

import database, schemas, crud, security, models

router = APIRouter(prefix="/tasks", tags=["tasks"])

                                                                               
def user_key_builder(func, namespace: str = "", request: Request = None, response=None, *args, **kwargs):
                                                                   
    user = kwargs.get("current_user")
    user_id = user.id if user else "anonymous"
    return f"{namespace}:{func.__module__}:{func.__name__}:{request.url}:{user_id}"


@router.post("/", response_model=schemas.TaskRead)
async def create_new_task(
    task_in: schemas.TaskCreate,
    db: AsyncSession = Depends(database.get_db),
    current_user: models.User = Depends(security.get_current_user)
):
    return await crud.create_task(db, task_in, user_id=current_user.id)

@router.get("/", response_model=List[schemas.TaskRead])
async def read_tasks(
    search: Optional[str] = Query(None, description="Поиск слова в заголовке или описании"),
    sort_by: Optional[str] = Query(None, description="Сортировка: title, status, date, priority"),
    top_n: Optional[int] = Query(None, description="Показать Топ-N задач"),
    db: AsyncSession = Depends(database.get_db),
    current_user: models.User = Depends(security.get_current_user)
):
    return await crud.get_user_tasks(
        db=db,
        user_id=current_user.id,
        search=search,
        sort_by=sort_by,
        top_n=top_n
    )

@router.get("/{task_id}", response_model=schemas.TaskRead)
@cache(expire=60, key_builder=user_key_builder)                                    
async def read_task(
    request: Request,                                                       
    task_id: int,
    db: AsyncSession = Depends(database.get_db),
    current_user: models.User = Depends(security.get_current_user)
):
    task = await crud.get_task_by_id(db, task_id, user_id=current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task

@router.put("/{task_id}", response_model=schemas.TaskRead)
async def update_existing_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    db: AsyncSession = Depends(database.get_db),
    current_user: models.User = Depends(security.get_current_user)
):
    task = await crud.update_task(db, task_id, task_in, user_id=current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена или доступ запрещен")
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_task(
    task_id: int,
    db: AsyncSession = Depends(database.get_db),
    current_user: models.User = Depends(security.get_current_user)
):
    success = await crud.delete_task(db, task_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return None