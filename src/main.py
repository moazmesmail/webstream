import secrets
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from pydantic import BaseModel
import uvicorn
import os

from .config import settings
from .webrtc import offer, cleanup

security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, settings.admin_username)
    correct_password = secrets.compare_digest(credentials.password, settings.admin_password)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await cleanup()

app = FastAPI(lifespan=lifespan)

class OfferParams(BaseModel):
    sdp: str
    type: str

@app.post("/offer")
async def process_offer(params: OfferParams, username: str = Depends(authenticate)):
    return await offer(params.model_dump())

@app.get("/", response_class=HTMLResponse)
async def index(username: str = Depends(authenticate)):
    # Serve the basic viewer HTML directly from the backend
    viewer_path = os.path.join(os.path.dirname(__file__), "viewer.html")
    with open(viewer_path, "r") as f:
        return f.read()

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=settings.api_port, reload=True)
