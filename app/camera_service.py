import os
import threading

import cv2

from .config import CAMERA_FPS, CAMERA_HEIGHT, CAMERA_INDEX, CAMERA_WIDTH


class CameraManager:
    _instance = None
    _instance_lock = threading.Lock()

    def __init__(self):
        self._camera = None
        self._camera_lock = threading.Lock()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def _open_camera(self):
        backends = []
        if os.name == "nt":
            backends.append(cv2.CAP_DSHOW)
        backends.append(cv2.CAP_ANY)

        for backend in backends:
            camera = cv2.VideoCapture(CAMERA_INDEX, backend)
            if camera.isOpened():
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
                camera.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
                return camera
            camera.release()

        raise RuntimeError(
            f"Cannot open camera index {CAMERA_INDEX}. Check webcam permissions and camera index."
        )

    def get_camera(self):
        with self._camera_lock:
            if self._camera is None or not self._camera.isOpened():
                self._camera = self._open_camera()
            return self._camera

    def check_camera(self):
        camera = self.get_camera()
        success, _ = camera.read()
        if not success:
            raise RuntimeError("Camera opened but could not read a frame.")
        return True

    def release_camera(self):
        with self._camera_lock:
            if self._camera is not None:
                self._camera.release()
                self._camera = None
