# WebRTC P2P Webcam Backend

A powerful, low-latency Python backend that reads from almost **any local camera or video source** (RTSP, HTTP, USB Webcams, local files) and streams it directly to a single viewer over the internet using WebRTC. 

By leveraging FastAPI and `ngrok`, this project establishes a direct Peer-to-Peer connection with internet viewers without requiring you to open ports on your router or host a cloud signaling server.

---

## 1. Prerequisites
- Python 3.12+
- `ffmpeg` installed on your system (Required by PyAV to decode streams)
  - Ubuntu/Debian: `sudo apt install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Windows: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or use `winget install ffmpeg`
- An [ngrok](https://ngrok.com/) account (free tier is perfect) or Cloudflare Tunnel to expose the local server.

---

## 2. Installation

Open your terminal, clone/navigate to this directory, and run:

```bash
# 1. Create a virtual environment
python -m venv .venv

# 2. Activate it
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r pyproject.toml
```

---

## 3. Configuration (`.env` file)

In the root folder, edit the `.env` file to configure your camera and security settings.

```ini
CAMERA_URL=0
ADMIN_USERNAME=admin
ADMIN_PASSWORD=secret
API_PORT=8000
```

### 📷 How to configure `CAMERA_URL` for ANY Protocol
Because this project uses FFmpeg (via PyAV) under the hood, it can ingest almost any video source. Change the `CAMERA_URL` in your `.env` file based on what you are trying to stream:

#### A. USB Webcams / Integrated Laptop Cameras
- **Linux**: `0`, `1`, or `/dev/video0`
- **Windows**: `video=Integrated Camera` (or use DirectShow device names)
- **macOS**: `0` (or AVFoundation indices)

#### B. IP Cameras (RTSP)
Standard security cameras (Hikvision, Dahua, Wyze with RTSP firmware).
- `CAMERA_URL=rtsp://username:password@192.168.1.100:554/stream1`
- `CAMERA_URL=rtsp://192.168.1.50:8554/live`

#### C. IP Cameras (HTTP / MJPEG)
Common for ESP32-CAMs or older webcams (e.g., DroidCam, IP Webcam app).
- `CAMERA_URL=http://192.168.1.120:8080/video`
- `CAMERA_URL=http://admin:admin@192.168.1.150/mjpeg.cgi`

#### D. Local Video Files (For testing)
You can stream a local MP4 file on a loop instead of a live camera.
- `CAMERA_URL=./sample_video.mp4`

#### E. Network Streams (UDP/RTMP)
- `CAMERA_URL=rtmp://localhost/live/stream`
- `CAMERA_URL=udp://127.0.0.1:1234`

---

## 4. Running the Backend

With your `.env` configured and your virtual environment activated, start the FastAPI server:

```bash
uvicorn src.main:app --port 8000
```
*You should see output indicating that Uvicorn is running on `http://0.0.0.0:8000`.*

If you want to test it locally first, open your web browser and go to `http://localhost:8000`. Enter your username and password, and you should see the video feed.

---

## 5. Streaming to the Internet (The Magic Step)

To let someone on the internet view the stream, we use a secure tunnel to expose port 8000.

1. Open a **new terminal window**.
2. Run ngrok pointing to your local API port:
   ```bash
   ngrok http 8000
   ```
3. Ngrok will display a "Forwarding" URL in the terminal that looks like this:
   `https://a1b2-c3d4.ngrok-free.app`
4. **Share this URL with your viewer.**

### The Viewer Experience:
1. The viewer opens the `https://...ngrok-free.app` URL on their phone or laptop.
2. Their browser prompts them for the Basic Authentication credentials (`ADMIN_USERNAME` and `ADMIN_PASSWORD` from your `.env`).
3. Once entered, the frontend HTML loads.
4. The browser securely communicates with your local backend over the ngrok tunnel to exchange WebRTC SDP offers.
5. The direct Peer-to-Peer video stream starts playing! 

*(Note: WebRTC attempts to establish a direct connection bypassing the tunnel for the actual video data to ensure the lowest possible latency. If a direct route isn't possible due to strict firewalls, it falls back to routing.)*
