import cv2
import numpy as np

class StyleClassifier:
    """Classifies outfit style based on visual features"""
    
    def __init__(self):
        self.styles = {
            'Formal': {
                'colors': [(0, 0, 0), (255, 255, 255), (30, 30, 60)],
                'patterns': 'low',
                'formality': 90
            },
            'Business Casual': {
                'colors': [(100, 100, 150), (200, 200, 200)],
                'patterns': 'medium',
                'formality': 70
            },
            'Casual': {
                'colors': 'varied',
                'patterns': 'medium',
                'formality': 40
            },
            'Sporty': {
                'colors': 'bright',
                'patterns': 'high',
                'formality': 20
            },
            'Streetwear': {
                'colors': 'bold',
                'patterns': 'high',
                'formality': 30
            },
            'Party/Evening': {
                'colors': 'vibrant',
                'patterns': 'varied',
                'formality': 75
            }
        }
    
    def classify(self, image):
        """Classify the style of the outfit"""
        # Extract features
        dominant_colors = self._extract_colors(image)
        pattern_complexity = self._analyze_patterns(image)
        brightness = self._calculate_brightness(dominant_colors)
        saturation = self._calculate_saturation(dominant_colors)
        
        # Score each style
        scores = {}
        for style_name, style_props in self.styles.items():
            score = self._calculate_style_score(
                style_name,
                dominant_colors,
                pattern_complexity,
                brightness,
                saturation
            )
            scores[style_name] = score
        
        # Get top style
        primary_style = max(scores, key=scores.get)
        confidence = scores[primary_style]
        
        # Generate description
        description = self._generate_description(
            primary_style,
            dominant_colors,
            pattern_complexity
        )
        
        return {
            'primary_style': primary_style,
            'confidence': round(confidence, 2),
            'all_scores': scores,
            'description': description,
            'dominant_colors': dominant_colors,
            'pattern_complexity': pattern_complexity
        }
    
    def _extract_colors(self, image, n_colors=5):
        """Extract dominant colors using k-means"""
        pixels = image.reshape(-1, 3).astype(np.float32)
        
        # K-means clustering
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        _, labels, centers = cv2.kmeans(
            pixels, n_colors, None, criteria, 10, cv2.KMEANS_PP_CENTERS
        )
        
        # Get dominant colors
        centers = centers.astype(np.uint8)
        return centers.tolist()
    
    def _analyze_patterns(self, image):
        """Analyze pattern complexity using edge detection"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        edge_density = np.sum(edges > 0) / edges.size
        
        if edge_density < 0.05:
            return 'low'
        elif edge_density < 0.15:
            return 'medium'
        else:
            return 'high'
    
    def _calculate_brightness(self, colors):
        """Calculate average brightness"""
        brightness = np.mean([np.mean(color) for color in colors])
        return brightness / 255.0
    
    def _calculate_saturation(self, colors):
        """Calculate average saturation"""
        hsv_colors = []
        for color in colors:
            bgr = np.uint8([[color]])
            hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
            hsv_colors.append(hsv[0][0][1])
        
        return np.mean(hsv_colors) / 255.0
    
    def _calculate_style_score(self, style_name, colors, patterns, brightness, saturation):
        """Calculate score for a specific style"""
        score = 50  # Base score
        
        if style_name == 'Formal':
            # Dark colors, low saturation, simple patterns
            if brightness < 0.4:
                score += 20
            if saturation < 0.3:
                score += 15
            if patterns == 'low':
                score += 15
        
        elif style_name == 'Business Casual':
            # Medium tones, moderate patterns
            if 0.3 < brightness < 0.7:
                score += 20
            if 0.2 < saturation < 0.5:
                score += 15
            if patterns == 'medium':
                score += 15
        
        elif style_name == 'Casual':
            # Varied, comfortable range
            if 0.4 < brightness < 0.8:
                score += 15
            if 0.3 < saturation < 0.7:
                score += 15
            score += 10  # Default casual points
        
        elif style_name == 'Sporty':
            # Bright, high saturation, patterns ok
            if brightness > 0.5:
                score += 15
            if saturation > 0.4:
                score += 20
            if patterns in ['medium', 'high']:
                score += 15
        
        elif style_name == 'Streetwear':
            # Bold colors, patterns common
            if saturation > 0.5:
                score += 20
            if patterns == 'high':
                score += 15
            score += 10
        
        elif style_name == 'Party/Evening':
            # Vibrant or elegant
            if saturation > 0.6 or brightness < 0.3:
                score += 20
            if patterns in ['medium', 'high']:
                score += 10
        
        return min(100, score)
    
    def _generate_description(self, style, colors, patterns):
        """Generate human-readable description"""
        descriptions = {
            'Formal': "Professional and polished look with classic elements. Perfect for business settings.",
            'Business Casual': "Smart and put-together while maintaining comfort. Great for office environments.",
            'Casual': "Relaxed and comfortable style for everyday wear. Versatile and approachable.",
            'Sporty': "Athletic and active aesthetic. Ideal for physical activities and casual outings.",
            'Streetwear': "Urban and trendy style with bold elements. Fashion-forward and expressive.",
            'Party/Evening': "Eye-catching and elegant look. Perfect for social events and celebrations."
        }
        
        return descriptions.get(style, "Contemporary style with unique characteristics.")
