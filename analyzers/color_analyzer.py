import cv2
import numpy as np
from sklearn.cluster import KMeans

class ColorAnalyzer:
    """Analyzes color harmony and palette"""
    
    def __init__(self):
        self.color_names = {
            'red': [(0, 50, 50), (10, 255, 255)],
            'orange': [(10, 50, 50), (25, 255, 255)],
            'yellow': [(25, 50, 50), (35, 255, 255)],
            'green': [(35, 50, 50), (85, 255, 255)],
            'cyan': [(85, 50, 50), (95, 255, 255)],
            'blue': [(95, 50, 50), (130, 255, 255)],
            'purple': [(130, 50, 50), (160, 255, 255)],
            'pink': [(160, 50, 50), (180, 255, 255)],
        }
    
    def analyze(self, image):
        """Analyze color harmony"""
        # Extract dominant colors
        dominant_colors = self._extract_dominant_colors(image, n_colors=5)
        
        # Convert to HSV for analysis
        hsv_colors = self._convert_to_hsv(dominant_colors)
        
        # Analyze harmony
        harmony_type, harmony_score = self._analyze_harmony(hsv_colors)
        
        # Calculate contrast
        contrast_level = self._calculate_contrast(dominant_colors)
        
        # Determine temperature
        temperature = self._determine_temperature(hsv_colors)
        
        # Generate description
        description = self._generate_description(
            harmony_type, contrast_level, temperature, len(dominant_colors)
        )
        
        # Color psychology
        psychology = self._color_psychology(hsv_colors)
        
        return {
            'harmony_type': harmony_type,
            'harmony_score': round(harmony_score, 2),
            'dominant_colors': dominant_colors,
            'num_colors': len(dominant_colors),
            'contrast_level': contrast_level,
            'temperature': temperature,
            'description': description,
            'psychology': psychology
        }
    
    def _extract_dominant_colors(self, image, n_colors=5):
        """Extract dominant colors using K-Means"""
        # Reshape image
        pixels = image.reshape(-1, 3)
        
        # Remove very dark pixels (likely background/shadows)
        mask = np.sum(pixels, axis=1) > 30
        pixels = pixels[mask]
        
        if len(pixels) < n_colors:
            return [[128, 128, 128]]  # Return gray if not enough pixels
        
        # K-Means clustering
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        colors = kmeans.cluster_centers_.astype(int).tolist()
        
        # Sort by frequency
        labels = kmeans.labels_
        counts = np.bincount(labels)
        sorted_indices = np.argsort(-counts)
        
        return [colors[i] for i in sorted_indices]
    
    def _convert_to_hsv(self, bgr_colors):
        """Convert BGR colors to HSV"""
        hsv_colors = []
        for color in bgr_colors:
            bgr = np.uint8([[color]])
            hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
            hsv_colors.append(hsv[0][0].tolist())
        return hsv_colors
    
    def _analyze_harmony(self, hsv_colors):
        """Analyze color harmony type and score"""
        if len(hsv_colors) < 2:
            return "Monochromatic", 70
        
        # Extract hues
        hues = [color[0] for color in hsv_colors]
        
        # Calculate hue differences
        hue_diffs = []
        for i in range(len(hues)):
            for j in range(i + 1, len(hues)):
                diff = min(abs(hues[i] - hues[j]), 180 - abs(hues[i] - hues[j]))
                hue_diffs.append(diff)
        
        avg_diff = np.mean(hue_diffs)
        
        # Determine harmony type
        if avg_diff < 15:
            harmony_type = "Monochromatic"
            score = 85
        elif avg_diff < 40:
            harmony_type = "Analogous"
            score = 90
        elif 160 < avg_diff < 180:
            harmony_type = "Complementary"
            score = 95
        elif 110 < avg_diff < 130:
            harmony_type = "Triadic"
            score = 88
        else:
            harmony_type = "Mixed"
            score = 65
        
        # Adjust score based on saturation balance
        saturations = [color[1] for color in hsv_colors]
        sat_variance = np.var(saturations)
        if sat_variance < 1000:
            score += 5
        
        return harmony_type, min(100, score)
    
    def _calculate_contrast(self, bgr_colors):
        """Calculate contrast level"""
        if len(bgr_colors) < 2:
            return "Low"
        
        # Calculate brightness values
        brightnesses = [np.mean(color) for color in bgr_colors]
        
        contrast = max(brightnesses) - min(brightnesses)
        
        if contrast < 50:
            return "Low"
        elif contrast < 120:
            return "Medium"
        else:
            return "High"
    
    def _determine_temperature(self, hsv_colors):
        """Determine color temperature"""
        warm_count = 0
        cool_count = 0
        
        for color in hsv_colors:
            hue = color[0]
            # Warm: red, orange, yellow (0-60)
            if hue < 60 or hue > 150:
                warm_count += 1
            # Cool: green, blue, purple (60-150)
            else:
                cool_count += 1
        
        if warm_count > cool_count:
            return "Warm"
        elif cool_count > warm_count:
            return "Cool"
        else:
            return "Neutral"
    
    def _generate_description(self, harmony, contrast, temperature, num_colors):
        """Generate color analysis description"""
        descriptions = {
            'Monochromatic': f"Uses {num_colors} shades of similar colors, creating a cohesive and elegant look.",
            'Analogous': f"Features {num_colors} colors that sit close together on the color wheel, producing a harmonious blend.",
            'Complementary': f"Combines {num_colors} opposite colors for a vibrant, eye-catching contrast.",
            'Triadic': f"Uses {num_colors} colors evenly spaced on the color wheel for a balanced, dynamic palette.",
            'Mixed': f"Features {num_colors} varied colors creating an eclectic, diverse aesthetic."
        }
        
        base_desc = descriptions.get(harmony, "Unique color combination.")
        temp_desc = f" The {temperature.lower()} tones create a {temperature.lower()} atmosphere."
        contrast_desc = f" {contrast} contrast adds {'drama' if contrast == 'High' else 'subtlety' if contrast == 'Low' else 'balance'}."
        
        return base_desc + temp_desc + contrast_desc
    
    def _color_psychology(self, hsv_colors):
        """Determine color psychology"""
        primary_hue = hsv_colors[0][0]
        
        if primary_hue < 10 or primary_hue > 170:
            return "Passionate and energetic"
        elif primary_hue < 30:
            return "Warm and welcoming"
        elif primary_hue < 60:
            return "Cheerful and optimistic"
        elif primary_hue < 90:
            return "Fresh and natural"
        elif primary_hue < 130:
            return "Calm and trustworthy"
        else:
            return "Creative and luxurious"
