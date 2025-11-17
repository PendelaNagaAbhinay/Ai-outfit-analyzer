import cv2
import numpy as np

class PoseDetector:
    """Detects body pose using MediaPipe"""
    
    def __init__(self):
        self.mp_pose = None
        self.pose = None
        self._initialize_mediapipe()
    
    def _initialize_mediapipe(self):
        """Initialize MediaPipe Pose"""
        try:
            import mediapipe as mp
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=True,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5
            )
        except Exception as e:
            print(f"Warning: Could not initialize MediaPipe: {e}")
            self.mp_pose = None
            self.pose = None
    
    def detect(self, image):
        """Detect pose landmarks in image"""
        if self.pose is None:
            return None
        
        try:
            # Convert to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Process
            results = self.pose.process(image_rgb)
            
            if not results.pose_landmarks:
                return None
            
            # Extract landmarks
            landmarks = []
            for landmark in results.pose_landmarks.landmark:
                landmarks.append([
                    landmark.x,
                    landmark.y,
                    landmark.visibility
                ])
            
            return {
                'landmarks': landmarks,
                'detected': True
            }
        
        except Exception as e:
            print(f"Pose detection failed: {e}")
            return None
    
    def draw_landmarks(self, image, pose_data):
        """Draw pose landmarks on image"""
        if pose_data is None or not pose_data.get('landmarks'):
            return image
        
        try:
            import mediapipe as mp
            mp_drawing = mp.solutions.drawing_utils
            mp_pose = mp.solutions.pose
            
            # Convert landmarks back to MediaPipe format
            from mediapipe.framework.formats import landmark_pb2
            
            landmarks = pose_data['landmarks']
            pose_landmarks = landmark_pb2.NormalizedLandmarkList()
            
            for lm in landmarks:
                landmark = pose_landmarks.landmark.add()
                landmark.x = lm[0]
                landmark.y = lm[1]
                landmark.visibility = lm[2]
            
            # Draw
            annotated_image = image.copy()
            mp_drawing.draw_landmarks(
                annotated_image,
                pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )
            
            return annotated_image
        
        except Exception as e:
            print(f"Could not draw landmarks: {e}")
            return image
    
    def get_body_measurements(self, landmarks, image_shape):
        """Calculate basic body measurements"""
        if not landmarks:
            return None
        
        height, width = image_shape[:2]
        
        # Convert normalized coordinates to pixels
        def to_pixels(landmark):
            return (int(landmark[0] * width), int(landmark[1] * height))
        
        # Key landmarks
        left_shoulder = to_pixels(landmarks[11])
        right_shoulder = to_pixels(landmarks[12])
        left_hip = to_pixels(landmarks[23])
        right_hip = to_pixels(landmarks[24])
        
        # Calculate measurements
        shoulder_width = np.linalg.norm(
            np.array(left_shoulder) - np.array(right_shoulder)
        )
        
        hip_width = np.linalg.norm(
            np.array(left_hip) - np.array(right_hip)
        )
        
        torso_length = np.linalg.norm(
            np.array(left_shoulder) - np.array(left_hip)
        )
        
        return {
            'shoulder_width': shoulder_width,
            'hip_width': hip_width,
            'torso_length': torso_length,
            'shoulder_to_hip_ratio': shoulder_width / hip_width if hip_width > 0 else 1.0
        }
