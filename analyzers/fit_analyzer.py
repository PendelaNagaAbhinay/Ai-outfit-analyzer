import cv2
import numpy as np

class FitAnalyzer:
    """Analyzes outfit fit based on body proportions"""
    
    def __init__(self):
        self.landmark_connections = [
            (11, 12),  # Shoulders
            (11, 13),  # Left arm
            (12, 14),  # Right arm
            (11, 23),  # Left torso
            (12, 24),  # Right torso
            (23, 24),  # Hips
        ]
    
    def analyze(self, image, pose_data):
        """Analyze fit quality"""
        if pose_data is None or not pose_data.get('landmarks'):
            return self._generate_no_pose_result()
        
        landmarks = pose_data['landmarks']
        height, width = image.shape[:2]
        
        # Calculate fit metrics
        shoulder_fit = self._analyze_shoulder_fit(landmarks, width)
        torso_fit = self._analyze_torso_fit(landmarks, height)
        proportion_score = self._analyze_proportions(landmarks, height, width)
        
        # Calculate overall score
        overall_score = (shoulder_fit + torso_fit + proportion_score) / 3
        
        # Determine rating
        if overall_score >= 80:
            rating = "Excellent Fit"
        elif overall_score >= 65:
            rating = "Good Fit"
        elif overall_score >= 50:
            rating = "Acceptable Fit"
        else:
            rating = "Needs Adjustment"
        
        # Generate detailed feedback
        details = self._generate_fit_details(
            shoulder_fit, torso_fit, proportion_score
        )
        
        return {
            'overall_rating': rating,
            'score': round(overall_score, 2),
            'shoulder_fit': round(shoulder_fit, 2),
            'torso_fit': round(torso_fit, 2),
            'proportion_score': round(proportion_score, 2),
            'details': details
        }
    
    def _generate_no_pose_result(self):
        '''Generate result when pose detection fails'''
        return {
            'overall_rating': "Unable to Assess",
            'score': 0,
            'shoulder_fit': 0,
            'torso_fit': 0,
            'proportion_score': 0,
            'details': "Could not detect body pose. Please ensure full body is visible in good lighting."
        }
    
    def _analyze_shoulder_fit(self, landmarks, width):
        '''Analyze shoulder fit'''
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]
        
        # Calculate shoulder width
        shoulder_width = abs(right_shoulder[0] - left_shoulder[0]) * width
        
        # Ideal shoulder width is roughly 15-20% of image width
        ideal_ratio = 0.175
        actual_ratio = shoulder_width / width
        
        # Score based on how close to ideal
        deviation = abs(actual_ratio - ideal_ratio) / ideal_ratio
        score = max(0, 100 - (deviation * 200))
        
        return score
    
    def _analyze_torso_fit(self, landmarks, height):
        '''Analyze torso fit'''
        # Check if torso landmarks are visible
        if landmarks[23][2] < 0.5 or landmarks[24][2] < 0.5:
            return 50  # Default score if not visible
        
        left_shoulder = landmarks[11]
        left_hip = landmarks[23]
        
        # Calculate torso length
        torso_length = abs(left_hip[1] - left_shoulder[1]) * height
        
        # Ideal torso is roughly 30-35% of image height
        ideal_ratio = 0.325
        actual_ratio = torso_length / height
        
        deviation = abs(actual_ratio - ideal_ratio) / ideal_ratio
        score = max(0, 100 - (deviation * 150))
        
        return score
    
    def _analyze_proportions(self, landmarks, height, width):
        '''Analyze overall body proportions'''
        # Check landmark visibility
        visible_landmarks = sum(1 for lm in landmarks if lm[2] > 0.5)
        visibility_score = (visible_landmarks / len(landmarks)) * 100
        
        # Check symmetry
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]
        
        shoulder_y_diff = abs(left_shoulder[1] - right_shoulder[1])
        symmetry_score = max(0, 100 - (shoulder_y_diff * 1000))
        
        # Combine scores
        proportion_score = (visibility_score + symmetry_score) / 2
        
        return proportion_score
    
    def _generate_fit_details(self, shoulder, torso, proportion):
        '''Generate detailed fit feedback'''
        details = []
        
        if shoulder >= 75:
            details.append("✓ Shoulders fit well")
        elif shoulder >= 50:
            details.append("• Shoulder fit is acceptable")
        else:
            details.append("✗ Shoulders may need adjustment")
        
        if torso >= 75:
            details.append("✓ Torso fit is excellent")
        elif torso >= 50:
            details.append("• Torso fit is adequate")
        else:
            details.append("✗ Torso fit could be improved")
        
        if proportion >= 75:
            details.append("✓ Overall proportions are balanced")
        else:
            details.append("• Consider adjusting overall fit")
        
        return "\n".join(details)
