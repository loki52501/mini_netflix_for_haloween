import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import get_db, Base
from models import Video

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="module")
def sample_video():
    return {
        "title": "Test Halloween Video",
        "description": "A spooky test video",
        "filename": "test_video.mp4",
        "original_filename": "test_video.mp4",
        "file_size": 1048576,
        "duration": 30.5,
        "status": "uploaded"
    }

def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Halloween" in response.json()["message"]

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_videos_empty(client):
    response = client.get("/api/videos")
    assert response.status_code == 200
    data = response.json()
    assert "videos" in data
    assert "total" in data
    assert "page" in data
    assert "per_page" in data

def test_get_video_not_found(client):
    response = client.get("/api/videos/999")
    assert response.status_code == 404

def test_upload_video_invalid_type(client):
    # Create a fake text file
    files = {"file": ("test.txt", b"fake content", "text/plain")}
    data = {"title": "Test Video"}
    
    response = client.post("/api/videos/upload", files=files, data=data)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]

def test_upload_video_missing_title(client):
    files = {"file": ("test.mp4", b"fake video content", "video/mp4")}
    data = {}  # Missing title
    
    response = client.post("/api/videos/upload", files=files, data=data)
    assert response.status_code == 422  # Validation error

def test_get_stream_info_not_found(client):
    response = client.get("/api/videos/999/stream")
    assert response.status_code == 404

def test_delete_video_not_found(client):
    response = client.delete("/api/videos/999")
    assert response.status_code == 404

def test_get_transcoding_status(client):
    response = client.get("/api/videos/1/transcoding-status")
    assert response.status_code == 200
    assert isinstance(response.json(), list)





