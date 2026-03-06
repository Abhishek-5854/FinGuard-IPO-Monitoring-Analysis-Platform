from fastapi import FastAPI
from routers import user_router, item_router
from database import init_db
import logging
import uvicorn
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables from .env file
load_dotenv()
app = FastAPI(title="FinGuard.AI", version="1.0.0")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
init_db()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(user_router, prefix="/users", tags=["users"])
app.include_router(item_router, prefix="/items", tags=["items"])
@app.get("/")
async def read_root():
    return {"message": "Welcome to FinGuard.AI"}
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)



