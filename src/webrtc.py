from aiortc import RTCPeerConnection, RTCSessionDescription, RTCConfiguration, RTCIceServer
from .media import UniversalCameraTrack
from .config import settings

# Store active peer connections
pcs = set()

async def offer(params: dict):
    offer_sdp = RTCSessionDescription(sdp=params["sdp"], type=params["type"])

    # Use Google's free public STUN server for NAT traversal
    config = RTCConfiguration([RTCIceServer("stun:stun.l.google.com:19302")])
    pc = RTCPeerConnection(configuration=config)
    pcs.add(pc)

    @pc.on("connectionstatechange")
    async def on_connectionstatechange():
        print("Connection state is", pc.connectionState)
        if pc.connectionState == "failed":
            await pc.close()
            pcs.discard(pc)

    # Attach the universal camera track to the stream
    camera_track = UniversalCameraTrack(settings.camera_url)
    pc.addTrack(camera_track)

    await pc.setRemoteDescription(offer_sdp)
    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)

    return {"sdp": pc.localDescription.sdp, "type": pc.localDescription.type}

async def cleanup():
    # Close all active connections on shutdown
    coros = [pc.close() for pc in pcs]
    for coro in coros:
        await coro
    pcs.clear()
