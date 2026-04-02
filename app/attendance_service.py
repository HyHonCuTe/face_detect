import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from .config import (
    ATTENDANCE_DIR,
    RECOGNITION_SAVE_INTERVAL_SECONDS,
)
from .data_store import (
    get_attendance_records as get_db_attendance_records,
    get_daily_employee_presence,
    get_employee_presence_for_date,
    get_last_attendance_status,
    get_recent_attendance_events,
    get_user_attendance_events_for_date,
    mark_latest_daily_event_as_tracking,
    record_attendance_event,
    update_attendance_status,
)


def _append_csv_log(
    name: str,
    user_id: str,
    event_type: str,
    timestamp: datetime,
    similarity: Optional[float] = None,
    liveness_score: Optional[float] = None,
):
    csv_path = ATTENDANCE_DIR / f"attendance_{timestamp.strftime('%Y-%m-%d')}.csv"
    is_new_file = not Path(csv_path).exists()

    with open(csv_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new_file:
            writer.writerow(
                ["Name", "User ID", "Time", "Event", "Similarity", "Liveness Score"]
            )
        writer.writerow(
            [
                name,
                user_id,
                timestamp.isoformat(),
                event_type,
                "" if similarity is None else f"{similarity:.4f}",
                "" if liveness_score is None else f"{liveness_score:.4f}",
            ]
        )


def _parse_iso_timestamp(value: Optional[str]):
    if not value:
        return None
    return datetime.fromisoformat(value)


def can_record_attendance(user_id: str, now: Optional[datetime] = None) -> bool:
    now = now or datetime.now()
    last_status = get_last_attendance_status(user_id)
    if not last_status:
        return True

    last_time = _parse_iso_timestamp(last_status["last_time"])
    if last_time is None:
        return True

    return (now - last_time) >= timedelta(seconds=RECOGNITION_SAVE_INTERVAL_SECONDS)


def minutes_until_next_attendance(user_id: str, now: Optional[datetime] = None) -> float:
    now = now or datetime.now()
    last_status = get_last_attendance_status(user_id)
    if not last_status:
        return 0.0

    last_time = _parse_iso_timestamp(last_status["last_time"])
    if last_time is None:
        return 0.0

    wait_time = timedelta(seconds=RECOGNITION_SAVE_INTERVAL_SECONDS) - (now - last_time)
    return max(wait_time.total_seconds() / 60.0, 0.0)


def seconds_until_next_save(user_id: str, now: Optional[datetime] = None) -> float:
    now = now or datetime.now()
    last_status = get_last_attendance_status(user_id)
    if not last_status:
        return 0.0

    last_time = _parse_iso_timestamp(last_status["last_time"])
    if last_time is None:
        return 0.0

    wait_time = timedelta(seconds=RECOGNITION_SAVE_INTERVAL_SECONDS) - (now - last_time)
    return max(wait_time.total_seconds(), 0.0)


def mark_attendance(
    name: str,
    user_id: str,
    similarity: Optional[float] = None,
    liveness_score: Optional[float] = None,
    source: str = "realtime",
):
    now = datetime.now()
    if not can_record_attendance(user_id, now):
        return None

    today = now.strftime("%Y-%m-%d")
    existing_events = get_user_attendance_events_for_date(user_id, today)
    event_type = "check-in" if not existing_events else "check-out"

    if existing_events:
        mark_latest_daily_event_as_tracking(user_id, today)

    timestamp = now.isoformat()

    record_attendance_event(
        user_id=user_id,
        name=name,
        event=event_type,
        timestamp=timestamp,
        similarity=similarity,
        liveness_score=liveness_score,
        source=source,
    )
    update_attendance_status(
        user_id=user_id,
        event=event_type,
        timestamp=timestamp,
        similarity=similarity,
        liveness_score=liveness_score,
    )
    _append_csv_log(name, user_id, event_type, now, similarity, liveness_score)

    presence_entry = get_employee_presence_for_date(user_id, today)

    return {
        "user_id": user_id,
        "name": name,
        "event": event_type,
        "captured_at": timestamp,
        "similarity": similarity,
        "liveness_score": liveness_score,
        "check_in_at": presence_entry["check_in_at"] if presence_entry else timestamp,
        "check_out_at": presence_entry["check_out_at"] if presence_entry else timestamp,
        "tracking_times": presence_entry["tracking_times"] if presence_entry else [],
        "recognition_count": presence_entry["recognition_count"] if presence_entry else 1,
    }


def get_attendance_records(date: Optional[str] = None):
    return get_db_attendance_records(date)


def get_today_attendance_records():
    return get_db_attendance_records(datetime.now().strftime("%Y-%m-%d"))


def get_recent_attendance(limit: int = 10):
    return get_recent_attendance_events(limit)


def get_daily_presence_board(date: Optional[str] = None):
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    return get_daily_employee_presence(date)
