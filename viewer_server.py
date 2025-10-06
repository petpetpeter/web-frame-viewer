from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
import asyncio
import base64
from threading import Lock

app = FastAPI()

channels = {}
channels_lock = Lock()

def get_channel(name: str):
    with channels_lock:
        if name not in channels:
            channels[name] = {"frame": None, "lock": Lock()}
        return channels[name]

@app.post("/upload_frame/{channel}")
async def upload_frame(channel: str, request: Request):
    data = await request.body()
    if not data:
        return Response("no data", status_code=400)
    if data.startswith(b"data:image"):
        data = base64.b64decode(data.split(b",", 1)[1])
    ch = get_channel(channel)
    with ch["lock"]:
        ch["frame"] = data
    return {"status": "ok", "channel": channel}

async def mjpeg_stream(channel: str):
    boundary = b"--frame"
    while True:
        ch = get_channel(channel)
        with ch["lock"]:
            frame = ch["frame"]
        if frame:
            yield boundary + b"\r\n"
            yield b"Content-Type: image/jpeg\r\n"
            yield b"Content-Length: " + f"{len(frame)}".encode() + b"\r\n\r\n"
            yield frame + b"\r\n"
        await asyncio.sleep(0.03)

@app.get("/video/{channel}")
async def video(channel: str):
    return StreamingResponse(
        mjpeg_stream(channel),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )

@app.get("/snapshot/{channel}")
async def snapshot(channel: str):
    ch = get_channel(channel)
    with ch["lock"]:
        frame = ch["frame"]
    if not frame:
        return Response("no frame", status_code=503)
    return Response(frame, media_type="image/jpeg")

@app.get("/channels")
async def list_channels():
    with channels_lock:
        return JSONResponse({"channels": list(channels.keys())})

@app.get("/")
async def index(request: Request):
    base_url = str(request.base_url).rstrip("/")
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <title>FastAPI Multi-Channel Viewer</title>
      <style>
        body {{ font-family:sans-serif; text-align:center; background:#111; color:#eee; }}
        .grid {{ display:flex; flex-wrap:wrap; justify-content:center; gap:10px; margin-top:20px; }}
        .cam {{ background:#222; border-radius:8px; padding:10px; }}
        img {{ max-width:320px; border-radius:8px; display:block; }}
        a {{ color:#8cf; font-size:0.9em; word-break:break-all; }}
        code {{ background:#333; padding:2px 6px; border-radius:4px; color:#9f9; }}
      </style>
    </head>
    <body>
      <h2>Multi-Channel MJPEG Viewer</h2>

      <p style="max-width:800px;margin:auto;">
        🧠 To stream frames here, send <b>JPEG bytes</b> via HTTP POST to:<br>
        <code>{base_url}/upload_frame/&lt;channel&gt;</code><br>
        Example:<br>
        <code>curl -X POST --data-binary @frame.jpg {base_url}/upload_frame/cam1</code>
      </p>

      <form onsubmit="event.preventDefault(); addChannel();">
        <input id="ch" placeholder="channel name" value="cam1"/>
        <button type="submit">Add Channel</button>
        <button type="button" onclick="refreshList()">↻ Refresh Known Channels</button>
      </form>

      <div id="known"></div>
      <div id="grid" class="grid"></div>

      <script>
        const grid = document.getElementById('grid');
        const knownDiv = document.getElementById('known');

        function addChannel(name) {{
          if (!name) name = document.getElementById('ch').value;
          const id = 'cam_'+name;
          if (document.getElementById(id)) return; // already added
          const div = document.createElement('div');
          div.className = 'cam';
          div.id = id;
          div.innerHTML = `
            <h3>${{name}}</h3>
            <a href="/video/${{name}}" target="_blank">/video/${{name}}</a>
            <img src="/video/${{name}}" onerror="this.src=''; this.alt='no feed'">
            <br><button onclick="removeChannel('${{id}}')">Remove</button>
          `;
          grid.appendChild(div);
        }}

        function removeChannel(id) {{
          const el = document.getElementById(id);
          if (el) el.remove();
        }}

        async function refreshList() {{
          const res = await fetch('/channels');
          const data = await res.json();
          knownDiv.innerHTML = '<p>📡 Known channels: ' +
            data.channels.map(c => `<a href="/video/${{c}}" target="_blank">${{c}}</a>`).join(', ') +
            '</p>';
        }}

        refreshList();
      </script>
    </body>
    </html>
    """
    return HTMLResponse(html)
