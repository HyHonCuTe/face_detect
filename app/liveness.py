from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from math import hypot
from typing import Deque, Dict, List, Tuple, Optional

import cv2
import numpy as np

from .config import (
    ENABLE_DEPTH_ANALYSIS,
    ENABLE_SCREEN_DETECTION,
    ENABLE_TEXTURE_ANALYSIS,
    MAX_DEPTH_RATIO,
    MAX_MOIRE_SCORE,
    MIN_COLOR_VARIANCE,
    MIN_DEPTH_RATIO,
    MIN_FACE_BRIGHTNESS,
    MIN_FACE_SHARPNESS,
    MIN_FACE_SIZE,
    MIN_LIVENESS_SCORE,
    MIN_LIVE_MOVEMENT,
    MIN_LIVE_POSE_VARIATION,
    MIN_TEXTURE_ENTROPY,
    REQUIRED_CONSECUTIVE_FRAMES,
    TRACK_EXPIRY_SECONDS,
)


@dataclass
class AntiSpoofResult:
    passed: bool
    texture_score: float
    depth_score: float
    screen_score: float
    message: str


@dataclass
class LivenessDecision:
    passed: bool
    score: float
    message: str
    quality_ok: bool
    consecutive_frames: int
    matched_frames: int
    anti_spoof: Optional[AntiSpoofResult] = None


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
    texture_scores: Deque[float] = field(default_factory=lambda: deque(maxlen=10))
    depth_scores: Deque[float] = field(default_factory=lambda: deque(maxlen=10))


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
    def _quality_check(face_crop, bbox) -> Tuple[bool, str]:
        left, top, right, bottom = bbox
        face_width = max(int(right - left), 0)
        face_height = max(int(bottom - top), 0)
        if min(face_width, face_height) < MIN_FACE_SIZE:
            return False, "Di chuyen gan camera hon"

        if face_crop.size == 0:
            return False, "Khong phat hien khuon mat"

        gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        brightness = float(np.mean(gray))

        if brightness < MIN_FACE_BRIGHTNESS:
            return False, "Tang anh sang len mat"

        if sharpness < MIN_FACE_SHARPNESS:
            return False, "Giu yen de anh ro net hon"

        return True, "Chat luong khuon mat dat yeu cau"

    @staticmethod
    def _compute_lbp(gray: np.ndarray, radius: int = 2, neighbors: int = 16) -> np.ndarray:
        """Compute Local Binary Pattern manually without scikit-image dependency."""
        rows, cols = gray.shape
        lbp = np.zeros_like(gray, dtype=np.uint8)

        for i in range(radius, rows - radius):
            for j in range(radius, cols - radius):
                center = gray[i, j]
                binary_code = 0
                for k in range(neighbors):
                    angle = 2 * np.pi * k / neighbors
                    x = j + radius * np.cos(angle)
                    y = i - radius * np.sin(angle)

                    x1, y1 = int(np.floor(x)), int(np.floor(y))
                    x2, y2 = min(x1 + 1, cols - 1), min(y1 + 1, rows - 1)

                    fx, fy = x - x1, y - y1
                    neighbor_val = (
                        (1 - fx) * (1 - fy) * gray[y1, x1] +
                        fx * (1 - fy) * gray[y1, x2] +
                        (1 - fx) * fy * gray[y2, x1] +
                        fx * fy * gray[y2, x2]
                    )

                    if neighbor_val >= center:
                        binary_code |= (1 << k)

                lbp[i, j] = binary_code

        return lbp

    @staticmethod
    def _texture_analysis(face_crop) -> Tuple[bool, float, str]:
        """Phan tich texture de phat hien anh in/man hinh."""
        if face_crop.size == 0 or face_crop.shape[0] < 32 or face_crop.shape[1] < 32:
            return True, 1.0, "Face crop qua nho"

        gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)

        resized = cv2.resize(gray, (64, 64))

        lbp = LivenessTracker._compute_lbp(resized, radius=2, neighbors=16)

        hist, _ = np.histogram(lbp.ravel(), bins=256, range=(0, 256))
        hist = hist.astype(float) / (hist.sum() + 1e-8)

        hist_nonzero = hist[hist > 0]
        entropy = -np.sum(hist_nonzero * np.log2(hist_nonzero + 1e-10))

        normalized_entropy = min(entropy / 8.0, 1.0)

        is_real = entropy >= MIN_TEXTURE_ENTROPY
        message = "Texture OK" if is_real else "Nghi ngo anh gia mao (texture)"

        return is_real, normalized_entropy, message

    @staticmethod
    def _depth_estimation(kps) -> Tuple[bool, float, str]:
        """Uoc luong do sau tu vi tri cac diem landmark 5 diem."""
        if kps is None or len(kps) < 5:
            return True, 1.0, "Khong du landmark"

        left_eye, right_eye, nose, left_mouth, right_mouth = kps[:5]

        eye_mid = (left_eye + right_eye) / 2.0
        eye_distance = float(np.linalg.norm(right_eye - left_eye)) + 1e-6

        nose_to_eye_mid = float(np.linalg.norm(nose - eye_mid))
        eye_nose_ratio = nose_to_eye_mid / eye_distance

        mouth_mid = (left_mouth + right_mouth) / 2.0
        vertical_dist = float(np.abs(mouth_mid[1] - eye_mid[1]))
        vertical_ratio = vertical_dist / eye_distance

        depth_features_ok = (
            MIN_DEPTH_RATIO <= eye_nose_ratio <= MAX_DEPTH_RATIO
            and vertical_ratio > 0.8
        )

        if MIN_DEPTH_RATIO <= eye_nose_ratio <= MAX_DEPTH_RATIO:
            center = (MIN_DEPTH_RATIO + MAX_DEPTH_RATIO) / 2
            deviation = abs(eye_nose_ratio - center) / (MAX_DEPTH_RATIO - center)
            depth_score = max(0, 1.0 - deviation)
        else:
            depth_score = 0.3

        message = "Depth OK" if depth_features_ok else "Nghi ngo mat phang 2D"

        return depth_features_ok, depth_score, message

    @staticmethod
    def _detect_screen_artifacts(face_crop) -> Tuple[bool, float, str]:
        """Phat hien moire pattern va reflection tu man hinh."""
        if face_crop.size == 0 or face_crop.shape[0] < 32 or face_crop.shape[1] < 32:
            return True, 1.0, "Face crop qua nho"

        gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        gray_float = gray.astype(np.float32)

        f_transform = np.fft.fft2(gray_float)
        f_shift = np.fft.fftshift(f_transform)
        magnitude = np.log(np.abs(f_shift) + 1)

        h, w = magnitude.shape
        cy, cx = h // 2, w // 2

        mask_size = min(h, w) // 8
        center_region = magnitude[cy-mask_size:cy+mask_size, cx-mask_size:cx+mask_size]
        outer_region = np.concatenate([
            magnitude[:mask_size, :].ravel(),
            magnitude[-mask_size:, :].ravel(),
            magnitude[:, :mask_size].ravel(),
            magnitude[:, -mask_size:].ravel(),
        ])

        center_energy = np.mean(center_region)
        outer_energy = np.mean(outer_region) if len(outer_region) > 0 else 0

        if center_energy > 0:
            moire_score = outer_energy / (center_energy + 1e-6)
        else:
            moire_score = 0

        b, g, r = cv2.split(face_crop)
        color_variance = np.var(b.astype(float)) + np.var(g.astype(float)) + np.var(r.astype(float))
        color_variance_per_channel = color_variance / 3

        no_moire = moire_score < MAX_MOIRE_SCORE
        good_color = color_variance_per_channel > MIN_COLOR_VARIANCE

        no_artifacts = no_moire and good_color

        screen_score = 1.0 if no_artifacts else max(0.3, 1.0 - moire_score)

        if not no_moire:
            message = "Phat hien moire pattern (man hinh)"
        elif not good_color:
            message = "Mau sac khong tu nhien"
        else:
            message = "Khong phat hien man hinh"

        return no_artifacts, screen_score, message

    @staticmethod
    def _anti_spoof_check(face_crop, kps) -> AntiSpoofResult:
        """Kiem tra tong hop cac chi so chong gia mao."""
        texture_ok, texture_score, texture_msg = True, 1.0, "Disabled"
        depth_ok, depth_score, depth_msg = True, 1.0, "Disabled"
        screen_ok, screen_score, screen_msg = True, 1.0, "Disabled"

        if ENABLE_TEXTURE_ANALYSIS:
            texture_ok, texture_score, texture_msg = LivenessTracker._texture_analysis(face_crop)

        if ENABLE_DEPTH_ANALYSIS:
            depth_ok, depth_score, depth_msg = LivenessTracker._depth_estimation(kps)

        if ENABLE_SCREEN_DETECTION:
            screen_ok, screen_score, screen_msg = LivenessTracker._detect_screen_artifacts(face_crop)

        all_passed = texture_ok and depth_ok and screen_ok

        if not texture_ok:
            message = texture_msg
        elif not depth_ok:
            message = depth_msg
        elif not screen_ok:
            message = screen_msg
        else:
            message = "Anti-spoof OK"

        return AntiSpoofResult(
            passed=all_passed,
            texture_score=texture_score,
            depth_score=depth_score,
            screen_score=screen_score,
            message=message,
        )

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
        anti_spoof = self._anti_spoof_check(face_crop, kps)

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
        track.texture_scores.append(anti_spoof.texture_score)
        track.depth_scores.append(anti_spoof.depth_score)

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

        avg_texture_score = sum(track.texture_scores) / max(len(track.texture_scores), 1)
        avg_depth_score = sum(track.depth_scores) / max(len(track.depth_scores), 1)

        anti_spoof_score = (
            0.5 * avg_texture_score
            + 0.3 * avg_depth_score
            + 0.2 * anti_spoof.screen_score
        )

        liveness_score = (
            0.22 * stability_score
            + 0.18 * movement_score
            + 0.18 * pose_score
            + 0.12 * similarity_score
            + 0.30 * anti_spoof_score
        )

        if not quality_ok:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message=quality_message,
                quality_ok=False,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
                anti_spoof=anti_spoof,
            )

        if not anti_spoof.passed:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message=anti_spoof.message,
                quality_ok=True,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
                anti_spoof=anti_spoof,
            )

        if track.consecutive_frames < REQUIRED_CONSECUTIVE_FRAMES:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message="Giu mat trong khung hinh mot chut",
                quality_ok=True,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
                anti_spoof=anti_spoof,
            )

        if pose_score < 0.35 and movement_score < 0.35:
            return LivenessDecision(
                passed=False,
                score=round(liveness_score, 3),
                message="Xoay dau nhe de xac minh",
                quality_ok=True,
                consecutive_frames=track.consecutive_frames,
                matched_frames=track.matched_frames,
                anti_spoof=anti_spoof,
            )

        passed = liveness_score >= MIN_LIVENESS_SCORE
        return LivenessDecision(
            passed=passed,
            score=round(liveness_score, 3),
            message="Xac minh thanh cong" if passed else "Can them chuyen dong tu nhien",
            quality_ok=True,
            consecutive_frames=track.consecutive_frames,
            matched_frames=track.matched_frames,
            anti_spoof=anti_spoof,
        )
