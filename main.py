from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend

from database import engine, Base
from routers import auth, tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
                                
  FastAPICache.init(InMemoryBackend(), prefix="fastapi-cache")

                           
  async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
  yield


app = FastAPI(title="Task Manager API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/")
async def read_root():
  return {"message": "Асинхронный сервер работает!"}