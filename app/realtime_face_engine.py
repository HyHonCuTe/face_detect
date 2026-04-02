import os
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from insightface.app import FaceAnalysis

from .attendance_service import (
    mark_attendance,
    seconds_until_next_save,
)
from .config import (
    ALLOW_STABLE_RECOGNITION_SAVE,
    FACE_MATCH_MARGIN,
    FACE_RECOGNITION_THRESHOLD,
    STABLE_RECOGNITION_MIN_FRAMES,
    STABLE_RECOGNITION_MIN_SCORE,
)
from .liveness import LivenessTracker

PROVIDER_LIST = [
    "CUDAExecutionProvider",
    "DmlExecutionProvider",
    "CPUExecutionProvider",
]

_face_analyzer = None
_active_provider = None
_face_database: Dict[str, Dict] = {}
_dataset_report = {"loaded_users": 0, "invalid_references": []}
_liveness_tracker = LivenessTracker()


def _normalize_embedding(embedding):
    norm = np.linalg.norm(embedding) + 1e-8
    return embedding / norm


def _cosine_similarity(vector_a, vector_b):
    return float(np.dot(vector_a, vector_b) / ((np.linalg.norm(vector_a) + 1e-8) * (np.linalg.norm(vector_b) + 1e-8)))


def initialize_face_analyzer():
    global _active_provider

    errors = []
    for provider in PROVIDER_LIST:
        try:
            analyzer = FaceAnalysis(name="buffalo_l", providers=[provider])
            ctx_id = -1 if provider == "CPUExecutionProvider" else 0
            analyzer.prepare(ctx_id=ctx_id, det_size=(640, 640))
            _active_provider = provider
            return analyzer
        except Exception as exc:
            errors.append(f"{provider}: {exc}")

    raise RuntimeError("Failed to initialize InsightFace. " + " | ".join(errors))


def get_face_analyzer():
    global _face_analyzer
    if _face_analyzer is None:
        _face_analyzer = initialize_face_analyzer()
    return _face_analyzer


def get_active_provider():
    return _active_provider


def get_face_database():
    return _face_database


def set_face_database(face_database: Dict[str, Dict], dataset_report: Optional[Dict] = None):
    global _face_database, _dataset_report
    _face_database = face_database
    if dataset_report is not None:
        _dataset_report = dataset_report


def get_engine_status():
    return {
        "provider": _active_provider,
        "loaded_users": len(_face_database),
        "dataset_report": _dataset_report,
    }


def _reference_embeddings(image):
    analyzer = get_face_analyzer()
    embeddings = []
    for candidate in (image, cv2.flip(image, 1)):
        faces = analyzer.get(candidate)
        if len(faces) != 1:
            continue
        embeddings.append(_normalize_embedding(faces[0].normed_embedding))
    return embeddings


def load_face_database(user_face_data) -> Tuple[Dict[str, Dict], Dict]:
    analyzer = get_face_analyzer()
    face_database = {}
    invalid_references = []

    for user_id, name, image_path in user_face_data:
        if not os.path.exists(image_path):
            invalid_references.append(
                {"user_id": user_id, "image_path": image_path, "reason": "missing_file"}
            )
            continue

        image = cv2.imread(image_path)
        if image is None:
            invalid_references.append(
                {"user_id": user_id, "image_path": image_path, "reason": "cannot_read_image"}
            )
            continue

        faces = analyzer.get(image)
        if len(faces) != 1:
            invalid_references.append(
                {
                    "user_id": user_id,
                    "image_path": image_path,
                    "reason": f"expected_1_face_found_{len(faces)}",
                }
            )
            continue

        embeddings = _reference_embeddings(image)
        if not embeddings:
            invalid_references.append(
                {
                    "user_id": user_id,
                    "image_path": image_path,
                    "reason": "could_not_extract_embedding",
                }
            )
            continue

        face_database[user_id] = {
            "info": {"user_id": user_id, "name": name},
            "embeddings": embeddings,
            "image_path": image_path,
        }

    dataset_report = {
        "loaded_users": len(face_database),
        "invalid_references": invalid_references,
    }
    return face_database, dataset_report


def recognize_face(face_embedding, face_database: Optional[Dict[str, Dict]] = None):
    database = face_database if face_database is not None else _face_database
    if not database:
        return None, -1.0, -1.0

    normalized_embedding = _normalize_embedding(face_embedding)
    ranked_matches = []

    for user_id, data in database.items():
        best_score = max(
            _cosine_similarity(normalized_embedding, reference_embedding)
            for reference_embedding in data["embeddings"]
        )
        ranked_matches.append((best_score, user_id, data))

    ranked_matches.sort(key=lambda item: item[0], reverse=True)

    best_score, _, best_data = ranked_matches[0]
    second_best_score = ranked_matches[1][0] if len(ranked_matches) > 1 else -1.0

    if best_score < FACE_RECOGNITION_THRESHOLD:
        return None, best_score, second_best_score

    if second_best_score >= 0 and (best_score - second_best_score) < FACE_MATCH_MARGIN:
        return None, best_score, second_best_score

    return best_data["info"], best_score, second_best_score


def _clip_bbox(bbox, frame_shape):
    height, width = frame_shape[:2]
    left = max(int(bbox[0]), 0)
    top = max(int(bbox[1]), 0)
    right = min(int(bbox[2]), width - 1)
    bottom = min(int(bbox[3]), height - 1)
    return left, top, right, bottom


def _draw_label(frame, lines, left, top, color):
    base_y = max(top - 15, 20)
    for index, line in enumerate(lines):
        y = base_y + (index * 18)
        cv2.putText(
            frame,
            line,
            (left, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
        )


def _can_save_from_stable_recognition(decision, similarity: float) -> bool:
    return (
        ALLOW_STABLE_RECOGNITION_SAVE
        and similarity >= STABLE_RECOGNITION_MIN_SCORE
        and decision.matched_frames >= STABLE_RECOGNITION_MIN_FRAMES
    )


def process_frame(frame, face_database: Optional[Dict[str, Dict]] = None):
    analyzer = get_face_analyzer()
    database = face_database if face_database is not None else _face_database
    display_frame = frame.copy()
    recognized_users: List[Dict] = []

    try:
        faces = analyzer.get(frame)
    except Exception as exc:
        cv2.putText(
            display_frame,
            f"Recognition error: {exc}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
        )
        return display_frame, recognized_users

    for face in faces:
        left, top, right, bottom = _clip_bbox(face.bbox, frame.shape)
        face_crop = frame[top:bottom, left:right]
        match_info, best_score, second_best_score = recognize_face(
            face.normed_embedding, database
        )

        if match_info is None:
            color = (0, 0, 255)
            label_lines = [
                f"Unknown | score {best_score:.2f}",
                "No confident employee match",
            ]
            cv2.rectangle(display_frame, (left, top), (right, bottom), color, 2)
            _draw_label(display_frame, label_lines, left, top, color)
            continue

        decision = _liveness_tracker.evaluate(
            user_id=match_info["user_id"],
            bbox=(left, top, right, bottom),
            kps=face.kps,
            similarity=best_score,
            face_crop=face_crop,
        )

        save_from_stable_recognition = _can_save_from_stable_recognition(
            decision, best_score
        )

        if decision.passed or save_from_stable_recognition:
            attendance_event = mark_attendance(
                name=match_info["name"],
                user_id=match_info["user_id"],
                similarity=best_score,
                liveness_score=decision.score,
                source="realtime-stable-match" if save_from_stable_recognition else "realtime",
            )
            if attendance_event is not None:
                _liveness_tracker.reset(match_info["user_id"])
                recognized_users.append(
                    {
                        "user_id": match_info["user_id"],
                        "name": match_info["name"],
                        "event": attendance_event["event"],
                        "captured_at": attendance_event["captured_at"],
                        "similarity": round(best_score, 4),
                        "liveness_score": decision.score,
                        "status": "attendance_recorded",
                    }
                )
                if save_from_stable_recognition and not decision.passed:
                    status_message = "Saved from stable recognition"
                    color = (0, 200, 120)
                else:
                    status_message = attendance_event["event"]
                    color = (0, 200, 0)
                check_in_at = attendance_event["check_in_at"][11:16]
                check_out_at = attendance_event["check_out_at"][11:16]
            else:
                wait_seconds = seconds_until_next_save(match_info["user_id"])
                status_message = f"Saved, wait {wait_seconds:.0f}s"
                color = (255, 180, 0)
                check_in_at = "--:--"
                check_out_at = "--:--"
        else:
            status_message = decision.message
            color = (0, 180, 255)
            check_in_at = "--:--"
            check_out_at = "--:--"

        label_lines = [
            f"{match_info['user_id']} | {match_info['name']}",
            f"score {best_score:.2f} | live {decision.score:.2f}",
            f"{status_message} | in {check_in_at} | out {check_out_at}",
        ]
        if second_best_score >= 0:
            label_lines.append(f"margin {best_score - second_best_score:.2f}")

        cv2.rectangle(display_frame, (left, top), (right, bottom), color, 2)
        _draw_label(display_frame, label_lines, left, top, color)

    return display_frame, recognized_users


def recognize_uploaded_image(image, face_database: Optional[Dict[str, Dict]] = None):
    analyzer = get_face_analyzer()
    database = face_database if face_database is not None else _face_database
    results = []

    for face in analyzer.get(image):
        match_info, best_score, second_best_score = recognize_face(
            face.normed_embedding, database
        )
        results.append(
            {
                "bbox": [int(value) for value in face.bbox.tolist()],
                "match": match_info,
                "similarity": round(best_score, 4),
                "second_best_similarity": round(second_best_score, 4),
                "live_check": "Static upload only tests recognition, not liveness.",
            }
        )

    return results
