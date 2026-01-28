from datetime import datetime, timezone

def get_current_time_str() -> str:
    return datetime.now(timezone.utc).isoformat()
