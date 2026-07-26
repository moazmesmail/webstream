import asyncio
import av
from aiortc import VideoStreamTrack

class UniversalCameraTrack(VideoStreamTrack):
    """
    Reads frames from any FFmpeg-supported URL (RTSP, HTTP, USB)
    and provides them to WebRTC.
    """
    def __init__(self, camera_url: str):
        super().__init__()
        self.camera_url = camera_url
        
        # If camera_url is just "0", "1", etc., format it for av on Linux (v4l2)
        if camera_url.isdigit():
            format_name = 'v4l2'
            camera_url = f"/dev/video{camera_url}"
            self.container = av.open(camera_url, format=format_name)
        else:
            self.container = av.open(camera_url, options={'rtsp_transport': 'tcp'}) 
            
        self.stream = self.container.streams.video[0]
        self.iterator = self.container.decode(video=0)

    async def recv(self):
        pts, time_base = await self.next_timestamp()
        
        # Read next frame from the camera (blocking call wrapped in executor)
        frame = await asyncio.to_thread(next, self.iterator)
        
        frame.pts = pts
        frame.time_base = time_base
        return frame
