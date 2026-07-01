# Real-Time Python Finger Detector

A premium real-time hand-tracking and finger-detection application built in Python using OpenCV and Google's MediaPipe.

---

## Features
- **Accurate 21-Joint Tracking**: Tracks full hand structure and landmarks in 3D space.
- **Dynamic HUD**: Overlay showing real-time finger count, individual finger status (UP/DOWN), and live FPS.
- **Aesthetic Highlight**: Active finger tips glow with custom highlights, and hands are marked with smart bounding boxes.
- **Natural Mirror Mode**: The camera stream is mirrored for standard webcam alignment.

---

## Setup & Running

### 1. Requirements
Ensure you are running **Python 3.12** (which is installed in the project's virtual environment).

### 2. Activate the Environment
Open your terminal (PowerShell/CMD) in the project directory (`d:\detection`) and run:
```powershell
.venv\Scripts\activate
```

### 3. Run the App
With the virtual environment activated, run:
```bash
python finger_detector.py
```

### 4. Controls
- **Quit**: Press the **`q`** key while active on the OpenCV window.
