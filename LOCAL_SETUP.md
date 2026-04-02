# Realtime Face Attendance - Local Setup

## 1. Input dataset format

- Put exactly one reference image per employee inside the `dataset/` folder.
- File name format:
  - `A00001.jpg`
  - `A00002.png`
  - Optional display name: `A00003_NguyenVanA.jpg`
- `Axxxxx` means:
  - `A` is fixed.
  - `xxxxx` is the 5-digit employee number.

## 2. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Optional on Windows with GPU:

```bash
pip install onnxruntime-directml
```

## 3. Run local server

```bash
python run_local.py
```

Open:

- Dashboard: `http://127.0.0.1:8080/dashboard`
- API docs: `http://127.0.0.1:8080/docs`

Runtime database:

- The app stores SQLite runtime data in a writable user-local folder.
- Default fallback path is similar to:
  - `C:\\Users\\<you>\\AppData\\Local\\Temp\\realtime_face_attendance\\attendance_runtime.db`

## 4. Local test workflow

1. Copy employee images into `dataset/`.
2. Open `/dashboard`.
3. Click `Reload Dataset`.
4. Confirm users appear in the right panel.
5. Stand in front of the webcam.
6. Look at the camera and turn your head slightly for 1-2 seconds.
7. Check the employee board on the dashboard:
   - `check-in` = first saved recognition of the day
   - `check-out` = latest saved recognition of the day
   - middle recognitions are stored and shown between them

Default save interval for the same employee is about 20 seconds to avoid spam.

## 5. Useful endpoints

- `POST /reload_dataset`
  - Rescan the `dataset/` folder and rebuild the recognition database.
- `POST /register_employee_image`
  - Upload one employee image directly from Swagger UI.
- `POST /recognize_image`
  - Upload a test image to check recognition without using the webcam.
- `GET /system_status`
  - Check camera state, dataset scan result, recognition provider and recent attendance.
- `GET /today_presence_board`
  - Return the fixed-board data per employee: first check-in, latest check-out and middle recognitions.

## 6. Anti-spoofing note

This version adds stronger local safeguards than the original project:

- stable recognition across multiple frames
- minimum face quality checks
- movement-based live verification
- pose variation check before marking attendance
- cooldown persisted in SQLite

Important:

- This improves resistance to static photo spoofing on a laptop webcam.
- It is still not a perfect production-grade PAD system against replay video, 3D masks, IR attacks, or advanced spoofing.
- For high-security deployment, use a dedicated anti-spoofing model and preferably depth or IR hardware.
