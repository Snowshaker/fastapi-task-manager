import enum
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class TaskStatus(str, enum.Enum):
  pending = "в ожидании"
  in_progress = "в работе"
  completed = "завершено"


class User(Base):
  __tablename__ = "users"

  id = Column(Integer, primary_key=True, index=True)
  username = Column(String, unique=True, index=True)
  hashed_password = Column(String)

  tasks = relationship("Task", back_populates="owner")


class Task(Base):
  __tablename__ = "tasks"

  id = Column(Integer, primary_key=True, index=True)
  title = Column(String, index=True)
  description = Column(String)
  status = Column(Enum(TaskStatus), default=TaskStatus.pending)
  priority = Column(Integer, default=0)

                                                                  
  created_at = Column(DateTime(timezone=True), server_default=func.now())

  user_id = Column(Integer, ForeignKey("users.id"))
  owner = relationship("User", back_populates="tasks")