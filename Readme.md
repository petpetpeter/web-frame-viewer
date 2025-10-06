# Multi-Channel MJPEG Frame Viewer

This project provides a FastAPI-based server for viewing live MJPEG streams from multiple channels, and a simple sender script to stream frames from a video file.

**Note:** Use this project if you have problems with `cv2.imshow` or GUI access (e.g., running on a server or headless environment). The web-based viewer lets you see frames in your browser without needing a local GUI.

![Frame Viewer Screenshot](./screenshot.png)

## Features

- **Multi-channel support:** View multiple camera feeds simultaneously.
- **MJPEG streaming:** Real-time frame updates via `/video/{channel}` endpoint.
- **Snapshot API:** Get the latest frame via `/snapshot/{channel}`.
- **Easy frame upload:** POST JPEG frames to `/upload_frame/{channel}`.
- **Web interface:** Add/remove channels and view feeds in your browser.

## Files

- [`viewer_server.py`](viewer_server.py): FastAPI server for frame viewing and management.
- [`sender.py`](sender.py): Example script to send frames from `sample.mp4` to the server.
- [`sample.mp4`](sample.mp4): Sample video file for testing.
- [`Dockerfile`](Dockerfile): Containerizes the FastAPI server.
- [`docker-compose.yml`](docker-compose.yml): Compose file for running the server (and optional sender).


## Usage

### 1. Build and Run with Docker

```sh
docker-compose up --build
```

The viewer server will be available at [http://localhost:5000](http://localhost:5000).

### 2. Send Frames

Install dependencies:

```sh
pip install opencv-python requests
```

Run the sender script:

```sh
python sender.py
```

This will stream frames from `sample.mp4` to channels `cam1` and `cam2`.

### 3. View Streams

Open [http://localhost:5000](http://localhost:5000) in your browser.  
Add channels (e.g., `cam1`, `cam2`) to view their MJPEG streams.

## API Endpoints

- `POST /upload_frame/{channel}`: Upload JPEG frame bytes.
- `GET /video/{channel}`: MJPEG stream for a channel.
- `GET /snapshot/{channel}`: Latest frame as JPEG.
- `GET /channels`: List known channels.
- `GET /`: Web interface.

## Example Frame Upload

```sh
curl -X POST --data-binary @frame.jpg http://localhost:5000/upload_frame/cam1
```

## License

MIT License