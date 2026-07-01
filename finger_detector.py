import cv2
import mediapipe as mp
import time
import math

def main():
    # Initialize MediaPipe Hands
    mp_hands = mp.solutions.hands
    
    # We configure the Hands model:
    # - static_image_mode=False: treats input images as a video stream (faster tracking)
    # - max_num_hands=2: track up to 2 hands
    # - min_detection_confidence=0.7: higher value reduces false detections
    # - min_tracking_confidence=0.7: higher value ensures tracking is stable
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    
    # Try to open the webcam
    # We try index 0 (default). If it fails, we can report an error.
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam. Please make sure a webcam is connected and not in use by another app.")
        return

    # Set camera resolution for a good balance between quality and performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("--- Finger Detector Started ---")
    print("Press 'q' in the window to quit.")

    prev_time = time.time()
    
    # Define finger names for status tracking
    finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Ignoring empty camera frame.")
            continue

        # Flip the frame horizontally for a natural mirror-like viewing experience
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape

        # Convert the BGR image to RGB as required by MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame and find hands
        results = hands.process(rgb_frame)

        # Draw a beautiful glassmorphism-style HUD container on the top left
        # We overlay a semi-transparent dark rectangle for high contrast
        overlay = frame.copy()
        cv2.rectangle(overlay, (20, 20), (380, 260), (30, 20, 20), -1)
        # Apply the overlay with transparency
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        # Add a sleek border around the HUD
        cv2.rectangle(frame, (20, 20), (380, 260), (255, 128, 0), 1)

        total_fingers = 0

        if results.multi_hand_landmarks:
            # We iterate through all detected hands
            for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                # Get the handedness (Left or Right) of this hand
                # Since the image is mirrored, MediaPipe's classification is mirrored too.
                # MediaPipe determines Left/Right relative to the hand itself.
                handedness = results.multi_handedness[hand_idx].classification[0].label
                
                # Extract coordinates of all 21 landmarks
                # We store them as a list of (x, y) pixels
                lm_list = []
                for lm in hand_landmarks.landmark:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append((cx, cy))

                # Finger detection state list (1 = open, 0 = closed)
                fingers = []

                # 1. THUMB DETECTOR
                # The thumb moves horizontally. We check the tip (4) relative to the IP joint (3).
                # Depending on Left/Right classification, the open direction is inverted.
                # In mirrored image:
                # - Right hand appears as Left hand on screen. If extended, thumb tip is to the right (x increases).
                # - Left hand appears as Right hand on screen. If extended, thumb tip is to the left (x decreases).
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
                # For these, we check if the tip y-coordinate is above the PIP joint y-coordinate.
                # In OpenCV, y decreases as you move up the frame.
                # - Index finger: Tip (8) vs PIP (6)
                # - Middle finger: Tip (12) vs PIP (10)
                # - Ring finger: Tip (16) vs PIP (14)
                # - Pinky finger: Tip (20) vs PIP (18)
                tips = [8, 12, 16, 20]
                pips = [6, 10, 14, 18]
                for tip, pip in zip(tips, pips):
                    if lm_list[tip][1] < lm_list[pip][1]:
                        fingers.append(1)
                    else:
                        fingers.append(0)

                # Update count
                hand_fingers_count = sum(fingers)
                total_fingers += hand_fingers_count

                # Define hand connections skeleton
                connections = [
                    (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
                    (0, 5), (5, 6), (6, 7), (7, 8),      # Index
                    (5, 9), (9, 10), (10, 11), (11, 12),  # Middle
                    (9, 13), (13, 14), (14, 15), (15, 16),# Ring
                    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17) # Pinky & base
                ]

                # Draw skeleton lines with a glowing gradient design
                for start, end in connections:
                    cv2.line(frame, lm_list[start], lm_list[end], (255, 180, 0), 2)

                # Draw joints with highlighting
                for idx, lm in enumerate(lm_list):
                    # Default colors (Electric Blue)
                    circle_color = (255, 255, 0)
                    circle_radius = 5
                    
                    # Highlight finger tips if they are open
                    if idx == 4 and fingers[0] == 1: # Thumb
                        circle_color = (0, 100, 255) # Bright orange
                        circle_radius = 8
                    elif idx == 8 and fingers[1] == 1: # Index
                        circle_color = (0, 100, 255)
                        circle_radius = 8
                    elif idx == 12 and fingers[2] == 1: # Middle
                        circle_color = (0, 100, 255)
                        circle_radius = 8
                    elif idx == 16 and fingers[3] == 1: # Ring
                        circle_color = (0, 100, 255)
                        circle_radius = 8
                    elif idx == 20 and fingers[4] == 1: # Pinky
                        circle_color = (0, 100, 255)
                        circle_radius = 8
                        
                    cv2.circle(frame, lm, circle_radius, circle_color, -1)
                    cv2.circle(frame, lm, circle_radius + 2, (255, 255, 255), 1)

                # Draw a sleek bounding box around the hand
                x_coords = [pt[0] for pt in lm_list]
                y_coords = [pt[1] for pt in lm_list]
                xmin, xmax = min(x_coords), max(x_coords)
                ymin, ymax = min(y_coords), max(y_coords)
                
                # Add padding
                padding = 20
                xmin = max(0, xmin - padding)
                xmax = min(w, xmax + padding)
                ymin = max(0, ymin - padding)
                ymax = min(h, ymax + padding)

                # Draw bounding box
                cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), (255, 0, 128), 2)
                
                # Add hand label (e.g. Left/Right Hand - 5 Fingers)
                label_text = f"{handedness} Hand: {hand_fingers_count} Up"
                cv2.putText(frame, label_text, (xmin, ymin - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                # Display finger status list in the HUD for the first tracked hand
                if hand_idx == 0:
                    cv2.putText(frame, f"Hand: {handedness}", (40, 130), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
                    for f_idx, name in enumerate(finger_names):
                        status = "UP" if fingers[f_idx] == 1 else "DOWN"
                        color = (0, 255, 0) if fingers[f_idx] == 1 else (0, 0, 255)
                        y_pos = 160 + f_idx * 18
                        cv2.putText(frame, f"- {name}:", (40, y_pos), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                        cv2.putText(frame, status, (140, y_pos), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        # Calculate Frame Rate (FPS)
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time

        # Update HUD Text
        cv2.putText(frame, "FINGER DETECTION HUD", (40, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 128, 0), 2)
        
        cv2.putText(frame, f"Fingers Count: {total_fingers}", (40, 95), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        cv2.putText(frame, f"FPS: {int(fps)}", (300, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        # Display the result frame
        cv2.imshow("Real-Time Finger Detector", frame)

        # Quit if 'q' key is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Clean up
    cap.release()
    cv2.destroyAllWindows()
    print("--- Application Closed Safely ---")

if __name__ == "__main__":
    main()
