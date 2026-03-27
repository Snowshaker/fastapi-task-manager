from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, desc, asc
import models, schemas, security

                                  
async def get_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(select(models.User).where(models.User.username == username))
    return result.scalars().first()

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

                          
async def create_task(db: AsyncSession, task_in: schemas.TaskCreate, user_id: int):
    db_task = models.Task(**task_in.model_dump(), user_id=user_id)
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

async def get_user_tasks(
    db: AsyncSession,
    user_id: int,
    search: Optional[str] = None,
    sort_by: Optional[str] = None,
    top_n: Optional[int] = None
):
    stmt = select(models.Task).where(models.Task.user_id == user_id)

                                                                         
    if search:
        stmt = stmt.where(
            or_(
                models.Task.title.icontains(search),
                models.Task.description.icontains(search)
            )
        )

                                   
    if top_n is not None:
                                                                       
        stmt = stmt.order_by(desc(models.Task.priority)).limit(top_n)
    elif sort_by:
                                            
        if sort_by == "title":
            stmt = stmt.order_by(asc(models.Task.title))
        elif sort_by == "status":
            stmt = stmt.order_by(asc(models.Task.status))
        elif sort_by == "date":
            stmt = stmt.order_by(desc(models.Task.created_at))
        elif sort_by == "priority":
            stmt = stmt.order_by(desc(models.Task.priority))

    result = await db.execute(stmt)
    return result.scalars().all()

async def get_task_by_id(db: AsyncSession, task_id: int, user_id: int):
    result = await db.execute(
        select(models.Task).where(models.Task.id == task_id, models.Task.user_id == user_id)
    )
    return result.scalars().first()

async def update_task(db: AsyncSession, task_id: int, task_in: schemas.TaskUpdate, user_id: int):
    db_task = await get_task_by_id(db, task_id, user_id)
    if not db_task:
        return None

    update_data = task_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)

    await db.commit()
    await db.refresh(db_task)
    return db_task

async def delete_task(db: AsyncSession, task_id: int, user_id: int):
    db_task = await get_task_by_id(db, task_id, user_id)
    if not db_task:
        return False

                                                                      
    await db.delete(db_task)
    await db.commit()
    return True