"""
Real-time Hand-Gesture Controlled Endless Runner Game
Complete Game with Gesture Detection
"""

import cv2
import time
import pygame
from game import Game

# Try to import MediaPipe and check version compatibility
try:
    import mediapipe as mp
except ModuleNotFoundError:
    print("=" * 60)
    print("ERROR: MediaPipe is not installed!")
    print("=" * 60)
    print("\nTo install MediaPipe, run:")
    print("  pip3 install mediapipe==0.10.9")
    print("\nOr if you need sudo:")
    print("  sudo pip3 install mediapipe==0.10.9")
    print("\nIf you get permission errors, try:")
    print("  pip3 install --user mediapipe==0.10.9")
    print("=" * 60)
    exit(1)

# Check if MediaPipe has the solutions API (required for this project)
if not hasattr(mp, 'solutions'):
    print("=" * 60)
    print("ERROR: MediaPipe version incompatible!")
    print("=" * 60)
    print("This project requires MediaPipe 0.10.9 or earlier (with 'solutions' API).")
    print("Current version appears to be MediaPipe 2.0+ which uses a different API.")
    print("\nTo fix this, run:")
    print("  pip3 uninstall mediapipe")
    print("  pip3 install mediapipe==0.10.9")
    print("\nOr if you need sudo:")
    print("  sudo pip3 uninstall mediapipe")
    print("  sudo pip3 install mediapipe==0.10.9")
    print("=" * 60)
    exit(1)

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Initialize webcam
cap = cv2.VideoCapture(0)

# Configure MediaPipe Hands
# max_num_hands=2 to detect both hands
# min_detection_confidence and min_tracking_confidence for reliability
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Step 3: Movement gesture detection variables
# Store smoothed index finger tip position for right hand
right_index_tip_smoothed = None  # (x, y) in normalized coordinates
smoothing_factor = 0.7  # Higher = more smoothing (0-1)

# Baseline position (normalized coordinates, 0-1)
# Positioned on right side and lower for comfortable hand placement
baseline_x = 0.75  # Right side (65% from left)
baseline_y = 0.65   # Lower position (60% from top)

# Movement thresholds (normalized coordinates, 0-1)
MIN_MOVEMENT_THRESHOLD = 0.05  # Minimum movement to trigger action
HORIZONTAL_THRESHOLD = 0.08    # Threshold for left/right detection
VERTICAL_THRESHOLD = 0.08      # Threshold for up/down detection

# Current detected action
current_action = "None"

# Step 4: Pinch detection variables for left hand
PINCH_DISTANCE_THRESHOLD = 0.04  # Normalized distance threshold for pinch (4% of screen)
DOUBLE_PINCH_TIME_WINDOW = 0.5   # Time window in seconds for double-pinch (400ms)
pinch_timestamps = []  # Store timestamps of pinch events
is_pinching = False
double_pinch_detected = False
last_double_pinch_time = 0

# Step 5: Feedback and performance tracking
previous_action = "None"
action_change_time = 0
fps_start_time = time.time()
fps_frame_count = 0
fps = 0
last_console_log_time = 0
console_log_interval = 0.5  # Log to console every 0.5 seconds

# Initialize Pygame
pygame.init()
game = Game()
game_screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Hand-Gesture Controlled Endless Runner")
clock = pygame.time.Clock()

print("=" * 60)
print("Hand-Gesture Controlled Endless Runner")
print("=" * 60)
print("\nControls:")
print("  RIGHT HAND - Movement:")
print("    • Move hand LEFT  → Move Left")
print("    • Move hand RIGHT → Move Right")
print("    • Move hand UP    → Jump")
print("    • Move hand DOWN  → Roll")
print("\n  LEFT HAND - Power:")
print("    • Double pinch (<0.5s) → Special power (invincibility)!")
print("\nPress 'q' in webcam window or close game window to quit")
print("Press 'r' in game window to restart")
print("=" * 60)
print("\nStarting webcam and game...\n")

running = True
while running:
    # Read frame from webcam
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break
    
    # Flip frame horizontally for mirror effect
    frame = cv2.flip(frame, 1)
    
    # Convert BGR to RGB (MediaPipe requires RGB)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process frame with MediaPipe Hands
    results = hands.process(rgb_frame)
    
    # Step 2: Classify and display left/right hands
    # Step 3: Track right hand for movement detection
    # Step 4: Track left hand for pinch detection
    left_hand_detected = False
    right_hand_detected = False
    right_index_tip_current = None
    left_index_tip = None
    left_thumb_tip = None
    
    if results.multi_hand_landmarks:
        # Iterate through detected hands and their classifications
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Get hand classification (left or right)
            hand_label = results.multi_handedness[idx].classification[0].label
            hand_score = results.multi_handedness[idx].classification[0].score
            
            # Track which hands are detected
            if hand_label == "Left":
                left_hand_detected = True
                # Step 4: Get left hand index finger tip (landmark 8) and thumb tip (landmark 4)
                left_index_tip = hand_landmarks.landmark[8]
                left_thumb_tip = hand_landmarks.landmark[4]
            elif hand_label == "Right":
                right_hand_detected = True
                # Step 3: Get right hand index finger tip position (landmark 8)
                index_tip = hand_landmarks.landmark[8]
                right_index_tip_current = (index_tip.x, index_tip.y)
            
            # Draw landmarks and connections
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style()
            )
            
            # Get wrist position (landmark 0) for text placement
            h, w, _ = frame.shape
            wrist = hand_landmarks.landmark[0]
            text_x = int(wrist.x * w)
            text_y = int(wrist.y * h) - 10
            
            # Display hand label on screen
            label_text = f"{hand_label} Hand ({hand_score:.2f})"
            cv2.putText(frame, label_text, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Step 5: Calculate FPS
    fps_frame_count += 1
    current_time = time.time()
    if current_time - fps_start_time >= 1.0:
        fps = fps_frame_count / (current_time - fps_start_time)
        fps_frame_count = 0
        fps_start_time = current_time
    
    # Step 3: Movement gesture detection for right hand
    if right_index_tip_current:
        # Apply smoothing to reduce jitter
        if right_index_tip_smoothed is None:
            right_index_tip_smoothed = right_index_tip_current
        else:
            # Exponential moving average for smoothing
            right_index_tip_smoothed = (
                smoothing_factor * right_index_tip_smoothed[0] + (1 - smoothing_factor) * right_index_tip_current[0],
                smoothing_factor * right_index_tip_smoothed[1] + (1 - smoothing_factor) * right_index_tip_current[1]
            )
        
        # Calculate displacement from baseline
        dx = right_index_tip_smoothed[0] - baseline_x  # Horizontal displacement
        dy = baseline_y - right_index_tip_smoothed[1]   # Vertical displacement (flipped: up is positive)
        
        # Detect movement direction with thresholds
        abs_dx = abs(dx)
        abs_dy = abs(dy)
        
        # Only trigger if movement exceeds minimum threshold
        if abs_dx > MIN_MOVEMENT_THRESHOLD or abs_dy > MIN_MOVEMENT_THRESHOLD:
            # Determine primary direction (horizontal vs vertical)
            if abs_dx > abs_dy:
                # Horizontal movement
                if abs_dx > HORIZONTAL_THRESHOLD:
                    if dx > 0:
                        current_action = "MOVE RIGHT"
                    else:
                        current_action = "MOVE LEFT"
            else:
                # Vertical movement
                if abs_dy > VERTICAL_THRESHOLD:
                    if dy > 0:
                        current_action = "JUMP"
                    else:
                        current_action = "ROLL"
        else:
            current_action = "None"
    else:
        # No right hand detected, reset smoothed position
        right_index_tip_smoothed = None
        current_action = "None"
    
    # Step 5: Console logging for action changes
    if current_action != previous_action:
        action_change_time = current_time
        if current_action != "None":
            print(f"[ACTION] {current_action}")
        previous_action = current_action
    
    # Step 4: Pinch detection for left hand
    was_pinching = is_pinching
    is_pinching = False
    double_pinch_detected = False
    pinch_distance = None
    
    if left_index_tip and left_thumb_tip:
        # Calculate Euclidean distance between index finger tip and thumb tip
        dx = left_index_tip.x - left_thumb_tip.x
        dy = left_index_tip.y - left_thumb_tip.y
        distance = (dx * dx + dy * dy) ** 0.5
        pinch_distance = distance
        
        # Check if distance is below pinch threshold
        if distance < PINCH_DISTANCE_THRESHOLD:
            is_pinching = True
            
            # Detect pinch start (transition from not pinching to pinching)
            if not was_pinching:
                # Record pinch timestamp
                pinch_timestamps.append(current_time)
                
                # Check for double-pinch: two pinches within time window
                if len(pinch_timestamps) >= 2:
                    time_since_last_pinch = current_time - pinch_timestamps[-2]
                    if time_since_last_pinch <= DOUBLE_PINCH_TIME_WINDOW:
                        double_pinch_detected = True
                        last_double_pinch_time = current_time
                        # Step 5: Console log double-pinch
                        print(f"[POWER] DOUBLE PINCH ACTIVATED! (Time: {time_since_last_pinch:.3f}s)")
                        # Clear old timestamps to avoid triple-pinch detection
                        pinch_timestamps = [current_time]
    
    # Clean up old pinch timestamps (older than time window)
    pinch_timestamps = [ts for ts in pinch_timestamps if current_time - ts <= DOUBLE_PINCH_TIME_WINDOW]
    
    # Step 5: Display FPS in top-right corner
    h, w, _ = frame.shape
    fps_text = f"FPS: {fps:.1f}"
    cv2.putText(frame, fps_text, (w - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Display status in top-left corner
    status_y = 30
    cv2.putText(frame, "Left Hand: " + ("Detected" if left_hand_detected else "Not Detected"),
               (10, status_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, "Right Hand: " + ("Detected" if right_hand_detected else "Not Detected"),
               (10, status_y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Step 3: Display detected action (prominently)
    action_y = status_y + 90
    action_color = (0, 255, 255) if current_action != "None" else (128, 128, 128)
    cv2.putText(frame, f"Action: {current_action}", (10, action_y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, action_color, 2)
    
    # Step 4: Display pinch status
    pinch_y = action_y + 40
    if double_pinch_detected:
        cv2.putText(frame, "POWER: DOUBLE PINCH ACTIVATED!", (10, pinch_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    elif is_pinching:
        cv2.putText(frame, "Pinch: ACTIVE", (10, pinch_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    else:
        cv2.putText(frame, "Pinch: Inactive", (10, pinch_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (128, 128, 128), 2)
    
    # Draw baseline reference point (center of screen)
    h, w, _ = frame.shape
    center_x = int(baseline_x * w)
    center_y = int(baseline_y * h)
    cv2.circle(frame, (center_x, center_y), 5, (255, 0, 0), -1)  # Blue dot at baseline
    
    # Draw right hand index finger tip position if detected
    if right_index_tip_smoothed:
        tip_x = int(right_index_tip_smoothed[0] * w)
        tip_y = int(right_index_tip_smoothed[1] * h)
        cv2.circle(frame, (tip_x, tip_y), 8, (0, 255, 0), 2)  # Green circle for index finger tip
        # Draw line from baseline to index finger tip
        cv2.line(frame, (center_x, center_y), (tip_x, tip_y), (0, 255, 255), 2)
    
    # Step 4: Draw left hand pinch visualization
    if left_index_tip and left_thumb_tip:
        h, w, _ = frame.shape
        index_x = int(left_index_tip.x * w)
        index_y = int(left_index_tip.y * h)
        thumb_x = int(left_thumb_tip.x * w)
        thumb_y = int(left_thumb_tip.y * h)
        
        # Draw line between index and thumb
        line_color = (0, 255, 0) if is_pinching else (255, 255, 0)
        line_thickness = 3 if is_pinching else 2
        cv2.line(frame, (index_x, index_y), (thumb_x, thumb_y), line_color, line_thickness)
        
        # Draw circles on fingertips
        cv2.circle(frame, (index_x, index_y), 6, line_color, -1)
        cv2.circle(frame, (thumb_x, thumb_y), 6, line_color, -1)
        
        # Display distance if available
        if pinch_distance is not None:
            dist_text = f"Dist: {pinch_distance:.3f}"
            cv2.putText(frame, dist_text, (thumb_x + 10, thumb_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, line_color, 2)
    
    # Display frame (smaller window for gesture detection)
    cv2.imshow('Gesture Detection (Press Q to quit)', frame)
    
    # Update game with gesture actions
    game.update(current_action, double_pinch_detected)
    game.draw(game_screen)
    pygame.display.flip()
    
    # Handle pygame events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game.game_over:
                game.reset()
                print("[GAME] Restarted!")
    
    if not running:
        break
    
    # Limit game FPS
    clock.tick(60)
    
    # Exit on 'q' key press in OpenCV window
    if cv2.waitKey(1) & 0xFF == ord('q'):
        running = False
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
pygame.quit()
print("\n" + "=" * 60)
print(f"Final Score: {game.score}")
print("Game closed.")
print("=" * 60)
