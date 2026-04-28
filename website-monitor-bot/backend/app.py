from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from monitor import check_website, get_all_monitors, add_monitor, remove_monitor, get_history
from typing import Optional

app = FastAPI(title="Website Monitor Bot", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class MonitorRequest(BaseModel):
    url: str
    name: Optional[str] = ""
    check_interval: Optional[int] = 60

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("../frontend/index.html") as f:
        return f.read()

@app.post("/check")
async def check_single(req: MonitorRequest):
    """Check a single URL right now"""
    result = check_website(req.url)
    return result

@app.post("/monitors")
async def add(req: MonitorRequest):
    """Add a URL to the monitor list"""
    monitor = add_monitor(req.url, req.name or req.url)
    return monitor

@app.get("/monitors")
async def list_monitors():
    """Get all monitored sites"""
    return get_all_monitors()

@app.delete("/monitors/{monitor_id}")
async def remove(monitor_id: str):
    """Remove a monitor"""
    success = remove_monitor(monitor_id)
    if not success:
        raise HTTPException(status_code=404, detail="Monitor not found")
    return {"deleted": True}

@app.get("/history/{monitor_id}")
async def history(monitor_id: str):
    """Get check history for a monitor"""
    h = get_history(monitor_id)
    return {"history": h}

@app.post("/check-all")
async def check_all():
    """Check all monitored sites"""
    monitors = get_all_monitors()
    results = []
    for m in monitors:
        result = check_website(m["url"])
        result["id"] = m["id"]
        result["name"] = m["name"]
        results.append(result)
    return {"results": results}

@app.get("/health")
async def health():
    return {"status": "ok"}
