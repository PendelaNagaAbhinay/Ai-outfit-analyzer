import cv2
import numpy as np
from datetime import datetime
import os

class ReportGenerator:
    """Generates visual reports of outfit analysis"""
    
    def generate(self, image, results):
        """Generate complete analysis report"""
        # Create output directory
        os.makedirs('output', exist_ok=True)
        
        # Create report image
        report_height = 1400
        report_width = 1000
        report = np.ones((report_height, report_width, 3), dtype=np.uint8) * 255
        
        # Add title
        self._add_title(report, "AI OUTFIT ANALYSIS REPORT")
        
        # Add timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(report, timestamp, (20, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        # Add thumbnail image
        thumbnail = self._create_thumbnail(image, 300, 400)
        report[120:520, 350:650] = thumbnail
        
        y_pos = 560
        
        # Style Classification
        y_pos = self._add_section(report, y_pos, "STYLE CLASSIFICATION",
                                 results['style']['primary_style'],
                                 results['style']['confidence'],
                                 results['style']['description'])
        
        # Fit Assessment
        y_pos = self._add_section(report, y_pos, "FIT ASSESSMENT",
                                 results['fit']['overall_rating'],
                                 results['fit']['score'],
                                 results['fit']['details'])
        
        # Color Harmony
        y_pos = self._add_section(report, y_pos, "COLOR HARMONY",
                                 results['color']['harmony_type'],
                                 results['color']['harmony_score'],
                                 results['color']['description'])
        
        # Top Occasions
        occasions_text = "\n".join([
            f"{i+1}. {occ['name']}: {occ['score']}/100"
            for i, occ in enumerate(results['occasions'][:5])
        ])
        y_pos = self._add_section(report, y_pos, "TOP 5 OCCASIONS",
                                 "Best Matches", None, occasions_text)
        
        # Add color palette
        self._add_color_palette(report, results['color']['dominant_colors'], 1250)
        
        # Save report
        filename = f"outfit_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = os.path.join('output', filename)
        cv2.imwrite(filepath, report)
        
        return filepath
    
    def _add_title(self, image, title):
        """Add title to report"""
        cv2.rectangle(image, (0, 0), (1000, 100), (44, 62, 80), -1)
        cv2.putText(image, title, (50, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    
    def _create_thumbnail(self, image, width, height):
        """Create thumbnail of original image"""
        h, w = image.shape[:2]
        scale = min(width/w, height/h)
        new_w, new_h = int(w*scale), int(h*scale)
        
        resized = cv2.resize(image, (new_w, new_h))
        
        # Center in frame
        thumbnail = np.ones((height, width, 3), dtype=np.uint8) * 240
        y_offset = (height - new_h) // 2
        x_offset = (width - new_w) // 2
        thumbnail[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
        
        # Add border
        cv2.rectangle(thumbnail, (0, 0), (width-1, height-1), (200, 200, 200), 2)
        
        return thumbnail
    
    def _add_section(self, image, y_pos, title, value, score, description):
        """Add analysis section to report"""
        # Section title
        cv2.rectangle(image, (20, y_pos), (980, y_pos + 40), (52, 152, 219), -1)
        cv2.putText(image, title, (30, y_pos + 28), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        y_pos += 60
        
        # Value
        cv2.putText(image, f"Result: {value}", (40, y_pos), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (39, 174, 96), 2)
        
        y_pos += 35
        
        # Score bar
        if score is not None:
            cv2.putText(image, f"Score: {score}/100", (40, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            
            # Progress bar
            bar_width = int(score * 8)
            cv2.rectangle(image, (40, y_pos + 10), (840, y_pos + 30), (220, 220, 220), -1)
            
            # Color based on score
            if score >= 75:
                color = (39, 174, 96)
            elif score >= 50:
                color = (243, 156, 18)
            else:
                color = (231, 76, 60)
            
            cv2.rectangle(image, (40, y_pos + 10), (40 + bar_width, y_pos + 30), color, -1)
            
            y_pos += 45
        
        # Description
        self._add_wrapped_text(image, description, 40, y_pos, 920, 0.55)
        
        return y_pos + 90
    
    def _add_wrapped_text(self, image, text, x, y, max_width, font_scale):
        """Add wrapped text to image"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            size = cv2.getTextSize(test_line, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1)[0]
            
            if size[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        for i, line in enumerate(lines):
            cv2.putText(image, line, (x, y + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, (70, 70, 70), 1)
    
    def _add_color_palette(self, image, colors, y_pos):
        """Add color palette visualization"""
        cv2.putText(image, "COLOR PALETTE", (40, y_pos), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        y_pos += 30
        swatch_width = 150
        swatch_height = 80
        spacing = 20
        
        for i, color in enumerate(colors[:5]):
            x_pos = 40 + (i % 5) * (swatch_width + spacing)
            
            # Draw color swatch
            cv2.rectangle(image, 
                         (x_pos, y_pos), 
                         (x_pos + swatch_width, y_pos + swatch_height),
                         tuple(map(int, color)), -1)
            
            # Add border
            cv2.rectangle(image, 
                         (x_pos, y_pos), 
                         (x_pos + swatch_width, y_pos + swatch_height),
                         (200, 200, 200), 2)
