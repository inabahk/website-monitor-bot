import urllib.request
import urllib.error
import time
import uuid
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional

DATA_FILE = "monitors.json"

def load_data() -> Dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {"monitors": {}, "history": {}}

def save_data(data: Dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def check_website(url: str) -> Dict[str, Any]:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    start = time.time()
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 WebsiteMonitorBot/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            elapsed = round((time.time() - start) * 1000)
            status_code = response.status
            content = response.read(512).decode("utf-8", errors="ignore")
            return {
                "url": url,
                "status": "UP",
                "status_code": status_code,
                "response_time_ms": elapsed,
                "checked_at": datetime.utcnow().isoformat() + "Z",
                "content_preview": content[:100] if content else "",
                "error": None,
                "performance": classify_performance(elapsed),
            }
    except urllib.error.HTTPError as e:
        elapsed = round((time.time() - start) * 1000)
        return {
            "url": url,
            "status": "DOWN" if e.code >= 500 else "DEGRADED",
            "status_code": e.code,
            "response_time_ms": elapsed,
            "checked_at": datetime.utcnow().isoformat() + "Z",
            "content_preview": "",
            "error": f"HTTP {e.code}: {e.reason}",
            "performance": "N/A",
        }
    except urllib.error.URLError as e:
        elapsed = round((time.time() - start) * 1000)
        return {
            "url": url,
            "status": "DOWN",
            "status_code": None,
            "response_time_ms": elapsed,
            "checked_at": datetime.utcnow().isoformat() + "Z",
            "content_preview": "",
            "error": str(e.reason),
            "performance": "N/A",
        }
    except Exception as e:
        elapsed = round((time.time() - start) * 1000)
        return {
            "url": url,
            "status": "DOWN",
            "status_code": None,
            "response_time_ms": elapsed,
            "checked_at": datetime.utcnow().isoformat() + "Z",
            "content_preview": "",
            "error": str(e),
            "performance": "N/A",
        }

def classify_performance(ms: int) -> str:
    if ms < 300:
        return "Excellent"
    elif ms < 800:
        return "Good"
    elif ms < 2000:
        return "Slow"
    else:
        return "Very Slow"

def add_monitor(url: str, name: str) -> Dict:
    data = load_data()
    monitor_id = str(uuid.uuid4())[:8]
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    monitor = {
        "id": monitor_id,
        "url": url,
        "name": name,
        "added_at": datetime.utcnow().isoformat() + "Z",
        "last_status": None,
        "last_checked": None,
    }
    data["monitors"][monitor_id] = monitor
    data["history"][monitor_id] = []
    save_data(data)
    return monitor

def remove_monitor(monitor_id: str) -> bool:
    data = load_data()
    if monitor_id not in data["monitors"]:
        return False
    del data["monitors"][monitor_id]
    data["history"].pop(monitor_id, None)
    save_data(data)
    return True

def get_all_monitors() -> List[Dict]:
    data = load_data()
    return list(data["monitors"].values())

def get_history(monitor_id: str) -> List[Dict]:
    data = load_data()
    return data["history"].get(monitor_id, [])[-20:]

def record_check(monitor_id: str, result: Dict):
    data = load_data()
    if monitor_id not in data["monitors"]:
        return
    data["monitors"][monitor_id]["last_status"] = result["status"]
    data["monitors"][monitor_id]["last_checked"] = result["checked_at"]
    if monitor_id not in data["history"]:
        data["history"][monitor_id] = []
    data["history"][monitor_id].append(result)
    # keep last 50 checks
    data["history"][monitor_id] = data["history"][monitor_id][-50:]
    save_data(data)
