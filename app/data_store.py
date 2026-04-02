import sqlite3
from typing import Iterable, Optional

from .config import DB_PATH


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = MEMORY")
    connection.execute("PRAGMA temp_store = MEMORY")
    return connection


def setup_database():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS face_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                image_path TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, image_path),
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS attendance_status (
                user_id TEXT PRIMARY KEY,
                last_event TEXT NOT NULL,
                last_time TEXT NOT NULL,
                last_similarity REAL,
                last_liveness REAL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS attendance_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                name TEXT NOT NULL,
                event TEXT NOT NULL,
                captured_at TEXT NOT NULL,
                similarity REAL,
                liveness_score REAL,
                source TEXT DEFAULT 'realtime',
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_face_images_user_id
            ON face_images(user_id);

            CREATE INDEX IF NOT EXISTS idx_attendance_events_captured_at
            ON attendance_events(captured_at);
            """
        )


def check_user_exists(user_id: str) -> bool:
    with get_connection() as conn:
        row = conn.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone()
    return row is not None


def upsert_user(user_id: str, name: str):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO users (id, name)
            VALUES (?, ?)
            ON CONFLICT(id) DO UPDATE SET name = excluded.name
            """,
            (user_id, name),
        )


def delete_user(user_id: str):
    with get_connection() as conn:
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))


def replace_face_images(user_id: str, image_paths: Iterable[str]):
    normalized_paths = [str(path) for path in image_paths]
    with get_connection() as conn:
        conn.execute("DELETE FROM face_images WHERE user_id = ?", (user_id,))
        conn.executemany(
            "INSERT INTO face_images (user_id, image_path) VALUES (?, ?)",
            [(user_id, image_path) for image_path in normalized_paths],
        )


def add_face_image(user_id: str, image_path: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO face_images (user_id, image_path) VALUES (?, ?)",
            (user_id, str(image_path)),
        )


def prune_face_images(valid_paths: Iterable[str]):
    valid_paths = [str(path) for path in valid_paths]
    with get_connection() as conn:
        if not valid_paths:
            conn.execute("DELETE FROM face_images")
            return

        placeholders = ",".join("?" for _ in valid_paths)
        conn.execute(
            f"DELETE FROM face_images WHERE image_path NOT IN ({placeholders})",
            valid_paths,
        )


def prune_users_without_face_images():
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM users
            WHERE id NOT IN (SELECT DISTINCT user_id FROM face_images)
            """
        )


def get_all_users():
    with get_connection() as conn:
        rows = conn.execute("SELECT id, name FROM users ORDER BY id").fetchall()
    return [{"id": row["id"], "name": row["name"]} for row in rows]


def get_user_face_images(user_id: str):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT image_path FROM face_images WHERE user_id = ? ORDER BY created_at",
            (user_id,),
        ).fetchall()
    return [row["image_path"] for row in rows]


def get_user_face_data():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT u.id AS user_id, u.name AS name, f.image_path AS image_path
            FROM users u
            JOIN face_images f ON u.id = f.user_id
            ORDER BY u.id, f.created_at
            """
        ).fetchall()
    return [(row["user_id"], row["name"], row["image_path"]) for row in rows]


def get_last_attendance_status(user_id: str):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT last_event, last_time, last_similarity, last_liveness
            FROM attendance_status
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

    if row is None:
        return None

    return {
        "last_event": row["last_event"],
        "last_time": row["last_time"],
        "last_similarity": row["last_similarity"],
        "last_liveness": row["last_liveness"],
    }


def update_attendance_status(
    user_id: str,
    event: str,
    timestamp: str,
    similarity: Optional[float] = None,
    liveness_score: Optional[float] = None,
):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO attendance_status (
                user_id,
                last_event,
                last_time,
                last_similarity,
                last_liveness
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                last_event = excluded.last_event,
                last_time = excluded.last_time,
                last_similarity = excluded.last_similarity,
                last_liveness = excluded.last_liveness
            """,
            (user_id, event, timestamp, similarity, liveness_score),
        )


def record_attendance_event(
    user_id: str,
    name: str,
    event: str,
    timestamp: str,
    similarity: Optional[float] = None,
    liveness_score: Optional[float] = None,
    source: str = "realtime",
):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO attendance_events (
                user_id,
                name,
                event,
                captured_at,
                similarity,
                liveness_score,
                source
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, name, event, timestamp, similarity, liveness_score, source),
        )


def get_user_attendance_events_for_date(user_id: str, date: str):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, name, event, captured_at, similarity, liveness_score
            FROM attendance_events
            WHERE user_id = ? AND DATE(captured_at) = DATE(?)
            ORDER BY captured_at ASC, id ASC
            """,
            (user_id, date),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "name": row["name"],
            "event": row["event"],
            "captured_at": row["captured_at"],
            "similarity": row["similarity"],
            "liveness_score": row["liveness_score"],
        }
        for row in rows
    ]


def mark_latest_daily_event_as_tracking(user_id: str, date: str):
    with get_connection() as conn:
        latest_row = conn.execute(
            """
            SELECT id, event
            FROM attendance_events
            WHERE user_id = ? AND DATE(captured_at) = DATE(?)
            ORDER BY captured_at DESC, id DESC
            LIMIT 1
            """,
            (user_id, date),
        ).fetchone()

        if latest_row and latest_row["event"] == "check-out":
            conn.execute(
                "UPDATE attendance_events SET event = 'tracking' WHERE id = ?",
                (latest_row["id"],),
            )


def get_daily_employee_presence(date: Optional[str] = None):
    with get_connection() as conn:
        if date:
            rows = conn.execute(
                """
                SELECT user_id, name, event, captured_at, similarity, liveness_score
                FROM attendance_events
                WHERE DATE(captured_at) = DATE(?)
                ORDER BY captured_at ASC, id ASC
                """,
                (date,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT user_id, name, event, captured_at, similarity, liveness_score
                FROM attendance_events
                ORDER BY captured_at ASC, id ASC
                """
            ).fetchall()

    grouped = {}
    for row in rows:
        grouped.setdefault(row["user_id"], []).append(row)

    presence_rows = []
    for user_id, events in grouped.items():
        first_event = events[0]
        last_event = events[-1]
        tracking_times = [event["captured_at"] for event in events[1:-1]]

        presence_rows.append(
            {
                "user_id": user_id,
                "name": first_event["name"],
                "check_in_at": first_event["captured_at"],
                "check_out_at": last_event["captured_at"],
                "last_seen_at": last_event["captured_at"],
                "recognition_count": len(events),
                "tracking_times": tracking_times,
                "events": [
                    {
                        "event": event["event"],
                        "captured_at": event["captured_at"],
                        "similarity": event["similarity"],
                        "liveness_score": event["liveness_score"],
                    }
                    for event in events
                ],
                "latest_similarity": last_event["similarity"],
                "latest_liveness_score": last_event["liveness_score"],
            }
        )

    presence_rows.sort(key=lambda item: item["last_seen_at"], reverse=True)
    return presence_rows


def get_employee_presence_for_date(user_id: str, date: str):
    for row in get_daily_employee_presence(date):
        if row["user_id"] == user_id:
            return row
    return None


def get_attendance_records(date: Optional[str] = None):
    with get_connection() as conn:
        if date:
            rows = conn.execute(
                """
                SELECT user_id, name, event, captured_at, similarity, liveness_score
                FROM attendance_events
                WHERE DATE(captured_at) = DATE(?)
                ORDER BY captured_at DESC
                """,
                (date,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT user_id, name, event, captured_at, similarity, liveness_score
                FROM attendance_events
                ORDER BY captured_at DESC
                """
            ).fetchall()

    return [
        {
            "user_id": row["user_id"],
            "name": row["name"],
            "event": row["event"],
            "captured_at": row["captured_at"],
            "similarity": row["similarity"],
            "liveness_score": row["liveness_score"],
        }
        for row in rows
    ]


def get_recent_attendance_events(limit: int = 10):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT user_id, name, event, captured_at, similarity, liveness_score
            FROM attendance_events
            ORDER BY captured_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        {
            "user_id": row["user_id"],
            "name": row["name"],
            "event": row["event"],
            "captured_at": row["captured_at"],
            "similarity": row["similarity"],
            "liveness_score": row["liveness_score"],
        }
        for row in rows
    ]
