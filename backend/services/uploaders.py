from abc import ABC, abstractmethod
import asyncio
# Import Real Implementations
from services.youtube_auth import YouTubeAuth
from services.tiktok_uploader import SeleniumTikTokUploader
from services.facebook_uploader import SeleniumFacebookUploader
from googleapiclient.http import MediaFileUpload

class BaseUploader(ABC):
    @abstractmethod
    async def upload(self, video_path: str, metadata: dict) -> str:
        pass

class TikTokUploader(BaseUploader):
    async def upload(self, video_path: str, metadata: dict) -> str:
        uploader = SeleniumTikTokUploader()
        return await uploader.upload(video_path, metadata)

class YouTubeUploader(BaseUploader):
    async def upload(self, video_path: str, metadata: dict) -> str:
        try:
            auth = YouTubeAuth()
            youtube = auth.get_service()
            
            body = {
                'snippet': {
                    'title': metadata.get('title', 'Uploaded Video'),
                    'description': metadata.get('description', 'Uploaded via AutoReup AI'),
                    'tags': metadata.get('tags', []),
                    'categoryId': '22'
                },
                'status': {
                    'privacyStatus': metadata.get('privacy_status', 'private'),
                    'selfDeclaredMadeForKids': False
                }
            }
            
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
            request = youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    print(f"Uploaded {int(status.progress() * 100)}%")
            
            return f"https://www.youtube.com/watch?v={response.get('id')}"
        except Exception as e:
            return f"YouTube Upload Failed: {str(e)}"

class FacebookUploader(BaseUploader):
    async def upload(self, video_path: str, metadata: dict) -> str:
        uploader = SeleniumFacebookUploader()
        return await uploader.upload(video_path, metadata)

def get_uploader(platform: str) -> BaseUploader:
    platform = platform.lower()
    if "tiktok" in platform:
        return TikTokUploader()
    elif "youtube" in platform:
        return YouTubeUploader()
    elif "facebook" in platform:
        return FacebookUploader()
    return None
