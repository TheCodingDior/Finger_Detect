# Walkthrough: Python Finger Detection App

We have successfully set up your Python finger detection application under `d:\detection`.

## Summary of Changes

1.  **Installed Python 3.12**: Installed Python 3.12 (via `winget`) to resolve the incompatibility between MediaPipe and Python 3.13.
2.  **Created Virtual Environment**: Initialized a Python 3.12 virtual environment at `d:\detection\.venv`.
3.  **Installed Dependencies**: Installed `opencv-python` and pinned `mediapipe==0.10.14` inside the virtual environment to resolve the `AttributeError: module 'mediapipe' has no attribute 'solutions'` issue present in newer versions (0.10.15+).
4.  **Created Core Files**:
    *   [requirements.txt](file:///d:/detection/requirements.txt): Lists all required packages (with the pinned mediapipe version).
    *   [finger_detector.py](file:///d:/detection/finger_detector.py): The main Python script that captures your webcam feed, tracks up to 2 hands in real-time, counts fingers, and draws a beautiful, styled HUD on screen.
    *   [README.md](file:///d:/detection/README.md): Simple step-by-step setup and execution instructions.

---

## Code Highlight: `finger_detector.py`

Here is a snippet showing how we detect open fingers on a mirrored video stream:

```python
# 1. THUMB DETECTOR
# Handles hand mirroring by checking classification label (Left or Right)
if handedness == "Right":
    if lm_list[4][0] < lm_list[3][0]:
        fingers.append(1)
    else:
        fingers.append(0)
else:
    if lm_list[4][0] > lm_list[3][0]:
        fingers.append(1)
    else:
        fingers.append(0)

# 2. 4 FINGERS DETECTOR (Index, Middle, Ring, Pinky)
# Check if the finger tip y-coordinate is above the PIP joint y-coordinate
tips = [8, 12, 16, 20]
pips = [6, 10, 14, 18]
for tip, pip in zip(tips, pips):
    if lm_list[tip][1] < lm_list[pip][1]:
        fingers.append(1)
    else:
        fingers.append(0)
```

---

## How to Run

1. Open PowerShell or Command Prompt.
2. Navigate to your project directory:
   ```cmd
   d:
   cd \detection
   ```
3. Activate the virtual environment:
   ```cmd
   .venv\Scripts\activate
   ```
4. Run the detector:
   ```cmd
   python finger_detector.py
   ```
5. Press **`q`** to close the camera window and exit.
