import yt_dlp
import os
import asyncio

class VideoDownloader:
    def __init__(self, output_dir="temp"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    async def download(self, url: str):
        ydl_opts = {
            'format': 'best',
            'outtmpl': f'{self.output_dir}/%(id)s.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }
        
        # Run synchronous yt-dlp in a separate thread to avoid blocking event loop
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._download_sync, url, ydl_opts)

    def _download_sync(self, url, opts):
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            metadata = {
                'title': info.get('title', 'Unknown Title'),
                'description': info.get('description', ''),
                'tags': info.get('tags', []),
                'duration': info.get('duration', 0)
            }
            return filename, metadata
