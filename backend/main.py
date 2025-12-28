from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import asyncio
import json
from services.downloader import VideoDownloader
from services.uploaders import get_uploader

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProcessRequest(BaseModel):
    url: str
    platforms: List[str]
    custom_title: str = None
    custom_description: str = None
    tags: str = None
    privacy_status: str = "private" # Default to private

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def log(message: str):
    print(message)
    await manager.broadcast(message)

@app.post("/api/process")
async def process_video(request: ProcessRequest):
    await log(f"Starting process for: {request.url}")
    
    # 1. Download
    downloader = VideoDownloader()
    try:
        await log("Step 1: Downloading video...")
        video_path, metadata = await downloader.download(request.url)
        await log(f"Download complete: {metadata['title']}")
    except Exception as e:
        await log(f"Error downloading: {str(e)}")
        return {"status": "error", "message": str(e)}

    # 2. Merge Metadata
    if request.custom_title:
        metadata['title'] = request.custom_title
    if request.custom_description:
        metadata['description'] = request.custom_description
    if request.tags:
        metadata['tags'] = [tag.strip() for tag in request.tags.split(',')]
    
    metadata['privacy_status'] = request.privacy_status

    await log(f"Metadata ready: {metadata['title']}")

    # 3. Process/Upload for each platform
    for platform in request.platforms:
        uploader = get_uploader(platform)
        if uploader:
            await log(f"Step 2 ({platform}): Uploading...")
            try:
                result = await uploader.upload(video_path, metadata)
                await log(f"Upload to {platform} complete: {result}")
            except Exception as e:
                await log(f"Upload to {platform} failed: {str(e)}")
        else:
            await log(f"Skipping unknown platform: {platform}")

    await log("All tasks completed.")
    return {"status": "success"}
