from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Camera Input (Supports RTSP, HTTP MJPEG, or /dev/video0)
    camera_url: str = "0" # Default to local webcam, or use "rtsp://..."
    
    # Basic Authentication for the internet viewer
    admin_username: str = "admin"
    admin_password: str = "secret"
    
    # Local API
    api_port: int = 8000
    
    class Config:
        env_file = ".env"

settings = Settings()
