from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from math import hypot
from typing import Deque, Dict, List, Tuple

import cv2
import numpy as np

from .config import (
    MIN_FACE_BRIGHTNESS,
    MIN_FACE_SHARPNESS,
    MIN_FACE_SIZE,
    MIN_LIVENESS_SCORE,
    MIN_LIVE_MOVEMENT,
    MIN_LIVE_POSE_VARIATION,
    REQUIRED_CONSECUTIVE_FRAMES,
    TRACK_EXPIRY_SECONDS,
)


@dataclass
class LivenessDecision:
    passed: bool
    score: float
    message: str
    quality_ok: bool
    consecutive_frames: int
    matched_frames: int


@dataclass
class RecognitionTrack:
    first_seen: datetime
    last_seen: datetime
    consecutive_frames: int = 0
    matched_frames: int = 0
    similarities: Deque[float] = field(default_factory=lambda: deque(maxlen=20))
    centers: Deque[Tuple[float, float]] = field(default_factory=lambda: deque(maxlen=20))
    sizes: Deque[float] = field(default_factory=lambda: deque(maxlen=20))
    yaw_values: Deque[float] = field(default_factory=lambda: deque(maxlen=20))
    pitch_values: Deque[float] = field(default_factory=lambda: deque(maxlen=20))
    roll_values: Deque[float] = field(default_factory=lambda: deque(maxlen=20))


class LivenessTracker:
    def __init__(self):
        self._tracks: Dict[str, RecognitionTrack] = {}

    def reset(self, user_id: str):
        self._tracks.pop(user_id, None)

    def _cleanup(self, now: datetime):
        expired_users = [
            user_id
            for user_id, track in self._tracks.items()
            if (now - track.last_seen).total_seconds() > TRACK_EXPIRY_SECONDS
        ]
        for user_id in expired_users:
            self._tracks.pop(user_id, None)

    def _get_track(self, user_id: str, now: datetime):
        self._cleanup(now)
        track = self._tracks.get(user_id)
        if track is None or (now - track.last_seen).total_seconds() > TRACK_EXPIRY_SECONDS:
            track = RecognitionTrack(first_seen=now, last_seen=now)
            self._tracks[user_id] = track
        return track

    @staticmethod
    def _quality_check(face_crop, bbox):
        left, top, right, bottom = bbox
        face_width = max(int(right - left), 0)
        face_height = max(int(bottom - top), 0)
        if min(face_width, face_height) < MIN_FACE_SIZE:
            return False, "Move closer to the camera"

        if face_crop.size == 0:
            return False, "Face crop is empty"

        gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        brightness = float(np.mean(gray))

        if brightness < MIN_FACE_BRIGHTNESS:
            return False, "Increase lighting on your face"

        if sharpness < MIN_FACE_SHARPNESS:
            return False, "Hold still for a sharper face image"

        return True, "Face quality is acceptable"

    @staticmethod
    def _pose_signature(kps) -> Tuple[float, float, float]:
        left_eye, right_eye, nose, left_mouth, right_mouth = kps
        eye_mid = (left_eye + right_eye) / 2.0
        mouth_mid = (left_mouth + right_mouth) / 2.0
        eye_distance = float(np.linalg.norm(right_eye - left_eye)) + 1e-6
        mouth_width = float(np.linalg.norm(right_mouth - left_mouth)) + 1e-6

        yaw = float((nose[0] - eye_mid[0]) / eye_distance)
        pitch = float((mouth_mid[1] - eye_mid[1]) / eye_distance)
        roll = float((right_eye[1] - left_eye[1]) / eye_distance)
        mouth_skew = float((right_mouth[1] - left_mouth[1]) / mouth_width)
        return yaw, pitch + mouth_skew, roll

    @staticmethod
    def _movement_score(centers: List[Tuple[float, float]], sizes: List[float]):
        if len(centers) < 2:
            return 0.0

        anchor_x, anchor_y = centers[0]
        max_center_shift = max(hypot(x - anchor_x, y - anchor_y) for x, y in centers[1:])
        center_score = min(max_center_shift / MIN_LIVE_MOVEMENT, 1.0)

        first_size = max(sizes[0], 1.0)
        size_delta = max(abs(size - first_size) / first_size for size in sizes[1:])
        size_score = min(size_delta / 0.12, 1.0)
        return max(center_score, size_score)

    @staticmethod
    def _pose_score(values: List[float]):
        if len(values) < 2:
            return 0.0
        return min((max(values) - min(values)) / MIN_LIVE_POSE_VARIATION, 1.0)

    def evaluate(self, user_id: str, bbox, kps, similarity: float, face_crop) -> LivenessDecision:
        now = datetime.now()
        track = self._get_track(user_id, now)

        quality_ok, quality_message = self._quality_check(face_crop, bbox)
        track.last_seen = now
        track.matched_frames += 1
        track.consecutive_frames = track.consecutive_frames + 1 if quality_ok else 0

        center = ((bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0)
        size = max(float(bbox[2] - bbox[0]), float(bbox[3] - bbox[1]))
        yaw, pitch, roll = self._pose_signature(kps)

        track.similarities.append(float(similarity))
        track.centers.append(center)
        track.sizes.append(size)
        track.yaw_values.append(yaw)
        track.pitch_values.append(pitch)
        track.roll_values.append(roll)

        movement_score = self._movement_score(list(track.centers), list(track.sizes))
        yaw_score = self._pose_score(list(track.yaw_values))
        pitch_score = self._pose_score(list(track.pitch_values))
        roll_score = self._pose_score(list(track.roll_values))
        pose_score = max(yaw_score, pitch_score, roll_score)

        stability_score = min(
            track.consecutive_frames / max(REQUIRED_CONSECUTIVE_FRAMES, 1),
            1.0,
        )
        similarity_score = min(
            sum(track.similarities) / max(len(track.similarities), 1),
            1.0,
        )

        liveness_score = (
            0.35 * stability_score
            + 0.25 * movement_score
            + 0.25 * pose_score
            + 0.15 * similarity_score
        )

        if not quality_ok:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message=quality_message,
                quality_ok=False,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
            )

        if track.consecutive_frames < REQUIRED_CONSECUTIVE_FRAMES:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message="Stay in frame for a moment",
                quality_ok=True,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
            )

        if pose_score < 0.35 and movement_score < 0.35:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message="Turn your head slightly to verify liveness",
                quality_ok=True,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
            )

        passed = liveness_score >= MIN_LIVENESS_SCORE
        return LivenessDecision(
            passed=passed,
            score=round(liveness_score, 3),
            message="Live face verified" if passed else "Need a little more live movement",
            quality_ok=True,
            consecutive_frames=track.consecutive_frames,
            matched_frames=track.matched_frames,
        )
