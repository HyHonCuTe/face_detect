import os
import tempfile
from pathlib import Path

# Thiết lập tham số 
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
ATTENDANCE_DIR = BASE_DIR / "attendance_logs"


def _resolve_runtime_dir():
    candidate_roots = [
        os.getenv("FACEREC_RUNTIME_DIR"),
        tempfile.gettempdir(),
        os.getenv("LOCALAPPDATA"),
        str(Path.home() / ".face_attendance_runtime"),
    ]

    for root in candidate_roots:
        if not root:
            continue

        candidate = Path(root) / "realtime_face_attendance"
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            return candidate
        except OSError:
            continue

    fallback = BASE_DIR / ".runtime"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


RUNTIME_DIR = _resolve_runtime_dir()
DB_PATH = RUNTIME_DIR / "attendance_runtime.db"

for directory in (DATASET_DIR, ATTENDANCE_DIR):
    directory.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
EMPLOYEE_CODE_PREFIX = "A"
EMPLOYEE_CODE_DIGITS = 5

FACE_RECOGNITION_THRESHOLD = float(os.getenv("FACE_RECOGNITION_THRESHOLD", "0.58"))
FACE_MATCH_MARGIN = float(os.getenv("FACE_MATCH_MARGIN", "0.05"))
ATTENDANCE_INTERVAL_MINUTES = int(os.getenv("ATTENDANCE_INTERVAL_MINUTES", "5"))
RECOGNITION_SAVE_INTERVAL_SECONDS = int(
    os.getenv("RECOGNITION_SAVE_INTERVAL_SECONDS", "20")
)

MIN_FACE_SIZE = int(os.getenv("MIN_FACE_SIZE", "120"))
MIN_FACE_SHARPNESS = float(os.getenv("MIN_FACE_SHARPNESS", "35.0"))
MIN_FACE_BRIGHTNESS = float(os.getenv("MIN_FACE_BRIGHTNESS", "45.0"))

REQUIRED_CONSECUTIVE_FRAMES = int(os.getenv("REQUIRED_CONSECUTIVE_FRAMES", "8"))
TRACK_EXPIRY_SECONDS = float(os.getenv("TRACK_EXPIRY_SECONDS", "1.5"))
MIN_LIVE_MOVEMENT = float(os.getenv("MIN_LIVE_MOVEMENT", "12.0"))
MIN_LIVE_POSE_VARIATION = float(os.getenv("MIN_LIVE_POSE_VARIATION", "0.025"))
MIN_LIVENESS_SCORE = float(os.getenv("MIN_LIVENESS_SCORE", "0.70"))
ALLOW_STABLE_RECOGNITION_SAVE = _env_flag("ALLOW_STABLE_RECOGNITION_SAVE", True)
STABLE_RECOGNITION_MIN_FRAMES = int(
    os.getenv("STABLE_RECOGNITION_MIN_FRAMES", "3")
)
STABLE_RECOGNITION_MIN_SCORE = float(
    os.getenv("STABLE_RECOGNITION_MIN_SCORE", "0.72")
)

CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
CAMERA_WIDTH = int(os.getenv("CAMERA_WIDTH", "1280"))
CAMERA_HEIGHT = int(os.getenv("CAMERA_HEIGHT", "720"))
CAMERA_FPS = int(os.getenv("CAMERA_FPS", "30"))

# Anti-spoofing parameters
ENABLE_TEXTURE_ANALYSIS = _env_flag("ENABLE_TEXTURE_ANALYSIS", True)
ENABLE_DEPTH_ANALYSIS = _env_flag("ENABLE_DEPTH_ANALYSIS", True)
ENABLE_SCREEN_DETECTION = _env_flag("ENABLE_SCREEN_DETECTION", True)
MIN_TEXTURE_ENTROPY = float(os.getenv("MIN_TEXTURE_ENTROPY", "3.2"))
MIN_DEPTH_RATIO = float(os.getenv("MIN_DEPTH_RATIO", "0.20"))
MAX_DEPTH_RATIO = float(os.getenv("MAX_DEPTH_RATIO", "0.50"))
MAX_MOIRE_SCORE = float(os.getenv("MAX_MOIRE_SCORE", "0.15"))
MIN_COLOR_VARIANCE = float(os.getenv("MIN_COLOR_VARIANCE", "150.0"))

# Image preprocessing
ENABLE_FRAME_PREPROCESSING = _env_flag("ENABLE_FRAME_PREPROCESSING", True)
ENABLE_MULTI_EMBEDDINGS = _env_flag("ENABLE_MULTI_EMBEDDINGS", True)

# Cấu hình đường dẫn

# Tạo thư mục nếu chưa tồn tại
