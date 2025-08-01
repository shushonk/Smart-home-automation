import cv2
import mediapipe as mp
import time
import controller as cnt

# Wait for 2 seconds before starting
time.sleep(2.0)

# Initialize Mediapipe modules
mp_draw = mp.solutions.drawing_utils
mp_hand = mp.solutions.hands
mp_face_mesh = mp.solutions.face_mesh

# Define the fingertip IDs
tipIds = [4, 8, 12, 16, 20]

# Landmark indices for left and right eyes
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# Open the video camera
video = cv2.VideoCapture(0)

# Use Mediapipe Hands and Face Mesh modules
with mp_hand.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5) as hands, \
     mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
    
    while True:
        # Read a frame from the video
        ret, image = video.read()
        if not ret:
            break

        # Convert BGR image to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False

        # Process the frame with Mediapipe Hands and Face Mesh
        hand_results = hands.process(image)
        face_results = face_mesh.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        # Variables for eye states
        left_eye_closed = False
        right_eye_open = False

        # Face and eye detection
        if face_results.multi_face_landmarks:
            for face_landmarks in face_results.multi_face_landmarks:
                # Draw face mesh (optional)
                mp_draw.draw_landmarks(
                    image,
                    face_landmarks,
                    mp_face_mesh.FACEMESH_CONTOURS,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1)
                )
                
                # Calculate left eye vertical distance
                left_eye_points = [face_landmarks.landmark[i] for i in LEFT_EYE]
                left_eye_vert = abs(left_eye_points[1].y - left_eye_points[4].y)
                
                # Calculate right eye vertical distance
                right_eye_points = [face_landmarks.landmark[i] for i in RIGHT_EYE]
                right_eye_vert = abs(right_eye_points[1].y - right_eye_points[4].y)
                
                # Threshold for eye open/closed detection
                eye_threshold = 0.02
                
                # Check left eye state
                if left_eye_vert < eye_threshold:
                    left_eye_closed = True
                    cnt.led(0, "left_closed")
                    cv2.putText(image, "Left Eye Closed - LEDs OFF", (50, 50), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
                # Check right eye state
                if right_eye_vert > eye_threshold:
                    right_eye_open = True
                    cnt.led(0, "right_open")
                    cv2.putText(image, "Right Eye Open - LEDs ON", (50, 100), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # Hand detection (only if left eye is not closed)
        if not left_eye_closed:
            lmList = []
            if hand_results.multi_hand_landmarks:
                myHands = hand_results.multi_hand_landmarks[0]
                
                # Loop through landmarks and get their coordinates
                for id, lm in enumerate(myHands.landmark):
                    h, w, c = image.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lmList.append([id, cx, cy])
                
                # Draw landmarks and connections
                mp_draw.draw_landmarks(image, myHands, mp_hand.HAND_CONNECTIONS)

            # List to store finger state (open or closed)
            fingers = []

            # If landmarks are detected
            if len(lmList) != 0:
                # Check the state of each finger
                if lmList[tipIds[0]][1] > lmList[tipIds[0] - 1][1]:
                    fingers.append(1)
                else:
                    fingers.append(0)

                for id in range(1, 5):
                    if lmList[tipIds[id]][2] < lmList[tipIds[id] - 2][2]:
                        fingers.append(1)
                    else:
                        fingers.append(0)

                # Count the number of open fingers
                total = fingers.count(1)

                # Control the LED based on the finger count
                cnt.led(total)

                # Display finger count on the frame
                if total > 0:
                    cv2.rectangle(image, (20, 300), (270, 425), (0, 255, 0), cv2.FILLED)
                    cv2.putText(image, str(total), (45, 375), cv2.FONT_HERSHEY_SIMPLEX,
                                2, (255, 0, 0), 5)
                    cv2.putText(image, "LED", (100, 375), cv2.FONT_HERSHEY_SIMPLEX,
                                2, (255, 0, 0), 5)

        # Display the frame
        cv2.imshow("Frame", image)

        # Check for key press to exit the loop
        k = cv2.waitKey(1)
        if k == ord('q'):
            break

# Release video capture and close all windows
video.release()
cv2.destroyAllWindows()