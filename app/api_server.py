import re
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse

from .attendance_service import (
    get_attendance_records,
    get_daily_presence_board,
    get_recent_attendance,
    get_today_attendance_records,
)
from .camera_service import CameraManager
from .config import (
    ATTENDANCE_INTERVAL_MINUTES,
    CAMERA_HEIGHT,
    CAMERA_INDEX,
    CAMERA_WIDTH,
    DATASET_DIR,
    EMPLOYEE_CODE_DIGITS,
    EMPLOYEE_CODE_PREFIX,
    FACE_MATCH_MARGIN,
    FACE_RECOGNITION_THRESHOLD,
    RECOGNITION_SAVE_INTERVAL_SECONDS,
)
from .data_store import get_all_users, get_user_face_data, get_user_face_images, setup_database
from .dataset_manager import scan_dataset, sync_dataset_to_database
from .local_dashboard_kiosk import get_dashboard_html
from .realtime_face_engine import (
    get_active_provider,
    get_engine_status,
    get_face_analyzer,
    load_face_database,
    process_frame,
    recognize_uploaded_image,
    set_face_database,
)

EMPLOYEE_CODE_PATTERN = re.compile(
    rf"^{EMPLOYEE_CODE_PREFIX}\d{{{EMPLOYEE_CODE_DIGITS}}}$",
    re.IGNORECASE,
)


def _reload_dataset_runtime():
    sync_report = sync_dataset_to_database()
    face_database, dataset_report = load_face_database(get_user_face_data())
    merged_report = {
        **dataset_report,
        "scan": sync_report,
    }
    set_face_database(face_database, merged_report)
    return merged_report


def _camera_status():
    camera_status = {
        "camera_index": CAMERA_INDEX,
        "width": CAMERA_WIDTH,
        "height": CAMERA_HEIGHT,
        "ready": True,
        "error": None,
    }

    try:
        CameraManager.get_instance().check_camera()
    except Exception as exc:
        camera_status["ready"] = False
        camera_status["error"] = str(exc)

    return camera_status


def _build_dashboard_summary():
    dataset_scan = scan_dataset()
    engine_status = get_engine_status()
    today_records = get_today_attendance_records()
    recent_attendance = get_recent_attendance(12)
    employee_board = get_daily_presence_board()
    users = get_all_users()
    camera_status = _camera_status()

    earliest_check_in = min(
        (item["check_in_at"] for item in employee_board),
        default=None,
    )
    latest_check_out = max(
        (item["check_out_at"] for item in employee_board),
        default=None,
    )
    latest_presence = employee_board[0] if employee_board else None

    alerts = []
    if not camera_status["ready"]:
        alerts.append(
            {
                "level": "critical",
                "message": camera_status["error"] or "Camera is not ready.",
            }
        )
    if not users:
        alerts.append(
            {
                "level": "warning",
                "message": "Dataset is empty. Add employee images named Axxxxx.jpg.",
            }
        )
    if dataset_scan["duplicate_codes"]:
        alerts.append(
            {
                "level": "warning",
                "message": f"Duplicate employee codes: {', '.join(dataset_scan['duplicate_codes'])}",
            }
        )
    if dataset_scan["invalid_files"]:
        alerts.append(
            {
                "level": "warning",
                "message": f"{len(dataset_scan['invalid_files'])} dataset file(s) have invalid names or unsupported extensions.",
            }
        )

    invalid_references = engine_status.get("dataset_report", {}).get("invalid_references", [])
    if invalid_references:
        alerts.append(
            {
                "level": "warning",
                "message": f"{len(invalid_references)} reference image(s) could not be loaded into the recognition engine.",
            }
        )

    return {
        "generated_at": datetime.now().isoformat(),
        "camera": camera_status,
        "recognition": {
            "provider": get_active_provider(),
            "threshold": FACE_RECOGNITION_THRESHOLD,
            "margin": FACE_MATCH_MARGIN,
            "attendance_interval_minutes": ATTENDANCE_INTERVAL_MINUTES,
            "recognition_save_interval_seconds": RECOGNITION_SAVE_INTERVAL_SECONDS,
        },
        "dataset": {
            "employees": len(users),
            "valid_images": len(dataset_scan["employees"]),
            "invalid_files": len(dataset_scan["invalid_files"]),
            "duplicate_codes": len(dataset_scan["duplicate_codes"]),
            "invalid_references": len(invalid_references),
        },
        "today": {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_saved_events": len(today_records),
            "employees_seen": len(employee_board),
            "earliest_check_in": earliest_check_in,
            "latest_check_out": latest_check_out,
            "latest_presence": latest_presence,
        },
        "employee_board": employee_board,
        "recent_attendance": recent_attendance,
        "alerts": alerts,
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_database()
    _reload_dataset_runtime()
    yield
    CameraManager.get_instance().release_camera()


app = FastAPI(
    title="Realtime Face Attendance System",
    description="Realtime face attendance with dataset sync, local dashboard and basic liveness checks.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _validate_employee_code(employee_code: str):
    normalized_code = employee_code.strip().upper()
    if not EMPLOYEE_CODE_PATTERN.match(normalized_code):
        raise ValueError(
            f"Employee code must match the format {EMPLOYEE_CODE_PREFIX}{'x' * EMPLOYEE_CODE_DIGITS}."
        )
    return normalized_code


def _safe_name_fragment(value: Optional[str]):
    if not value:
        return ""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", value.strip())
    return cleaned.strip("_")


def _decode_upload(contents: bytes):
    image = cv2.imdecode(np.frombuffer(contents, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Uploaded file is not a readable image.")
    return image


@app.get("/", response_class=JSONResponse)
async def root():
    return {
        "message": "Realtime Face Attendance System",
        "dashboard": "/dashboard",
        "docs": "/docs",
        "video_feed": "/video_feed",
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    return HTMLResponse(get_dashboard_html())


@app.get("/users")
async def users():
    return {"users": get_all_users()}


@app.get("/user/{user_id}/faces")
async def user_faces(user_id: str):
    return {"user_id": user_id, "face_images": get_user_face_images(user_id)}


@app.get("/attendance/{date}")
async def attendance_by_date(date: str):
    return {"date": date, "records": get_attendance_records(date)}


@app.get("/today_attendance")
async def today_attendance():
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "records": get_today_attendance_records(),
    }


@app.get("/today_presence_board")
async def today_presence_board():
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "employees": get_daily_presence_board(),
    }


@app.get("/system_status")
async def system_status():
    dataset_scan = scan_dataset()
    engine_status = get_engine_status()
    camera_status = _camera_status()

    return {
        "camera": camera_status,
        "recognition": {
            "provider": get_active_provider(),
            "threshold": FACE_RECOGNITION_THRESHOLD,
            "margin": FACE_MATCH_MARGIN,
            "attendance_interval_minutes": ATTENDANCE_INTERVAL_MINUTES,
            "recognition_save_interval_seconds": RECOGNITION_SAVE_INTERVAL_SECONDS,
        },
        "dataset": dataset_scan,
        "engine": engine_status,
        "recent_attendance": get_recent_attendance(10),
    }


@app.get("/dashboard_summary")
async def dashboard_summary():
    return _build_dashboard_summary()


@app.post("/reload_dataset")
async def reload_dataset():
    report = _reload_dataset_runtime()
    return {"message": "Dataset reloaded successfully.", "report": report}


@app.post("/register_employee_image")
async def register_employee_image(
    employee_code: str = Form(...),
    name: Optional[str] = Form(None),
    face_image: UploadFile = File(...),
):
    try:
        normalized_code = _validate_employee_code(employee_code)
        image = _decode_upload(await face_image.read())
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"error": str(exc)})

    detected_faces = get_face_analyzer().get(image)
    if len(detected_faces) != 1:
        return JSONResponse(
            status_code=400,
            content={
                "error": f"Exactly 1 face is required in the reference image. Found {len(detected_faces)}."
            },
        )

    suffix = Path(face_image.filename or "").suffix.lower() or ".jpg"
    if suffix not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        suffix = ".jpg"

    name_fragment = _safe_name_fragment(name)
    file_name = f"{normalized_code}{suffix}" if not name_fragment else f"{normalized_code}_{name_fragment}{suffix}"
    target_path = DATASET_DIR / file_name

    for existing_file in DATASET_DIR.glob(f"{normalized_code}*"):
        if existing_file.is_file():
            existing_file.unlink()

    if not cv2.imwrite(str(target_path), image):
        return JSONResponse(
            status_code=500,
            content={"error": f"Could not save the reference image to {target_path}."},
        )

    report = _reload_dataset_runtime()
    return {
        "message": "Employee image registered successfully.",
        "employee_code": normalized_code,
        "saved_path": str(target_path),
        "report": report,
    }


@app.post("/recognize_image")
async def recognize_image(file: UploadFile = File(...)):
    try:
        image = _decode_upload(await file.read())
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"error": str(exc)})

    results = recognize_uploaded_image(image)
    return {"face_count": len(results), "results": results}


def generate_frames():
    camera = CameraManager.get_instance().get_camera()

    while True:
        success, frame = camera.read()
        if not success:
            break

        processed_frame, _ = process_frame(frame)
        ok, buffer = cv2.imencode(".jpg", processed_frame)
        if not ok:
            continue

        frame_bytes = buffer.tobytes()
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )


@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
