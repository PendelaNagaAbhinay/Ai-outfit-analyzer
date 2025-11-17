# 🎨 AI Outfit Analyzer - Practical MVP

A computer vision application that analyzes outfits and provides fashion recommendations.

## 🌟 Features

1. **Style Classification** - Identifies clothing styles (Formal, Casual, Sporty, etc.)
2. **Fit Assessment** - Analyzes how well clothes fit using pose detection
3. **Color Harmony Analysis** - Evaluates color combinations and palette
4. **Occasion Matching** - Rates outfit appropriateness for various events

## 🚀 Setup Instructions

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python main.py
```

## 📖 How to Use

1. **Upload Image**: Click "Upload Image" to select an outfit photo
2. **Use Webcam**: Click "Use Webcam" to capture live photo
3. **Analyze**: Click "Analyze Outfit" to get comprehensive analysis
4. **Save Report**: Results are automatically saved in the `output` folder

## 📊 Analysis Components

### Style Classification
- Detects: Formal, Business Casual, Casual, Sporty, Streetwear, Party
- Based on: Color analysis, pattern detection, formality indicators

### Fit Assessment
- Evaluates: Shoulder fit, sleeve length, torso fit, overall proportions
- Uses: MediaPipe pose detection and body landmark analysis

### Color Harmony
- Analyzes: Dominant colors, color combinations, contrast levels
- Provides: Harmony score, color psychology insights

### Occasion Matching
- Rates suitability for: 15+ different occasions
- Considers: Formality, colors, fit, style appropriateness

## 🎯 Best Practices for Analysis

- Use well-lit photos
- Full-body shots work best
- Stand straight facing camera
- Plain background preferred
- High-resolution images recommended

## ⚠️ Limitations

- Rule-based analysis (not deep learning)
- Lighting-sensitive
- Works best on standard poses
- Fashion is subjective - results are suggestions!

## 🔧 Project Structure

```
outfit_analyzer/
├── main.py                  # Entry point
├── gui/
│   └── app_window.py       # GUI interface
├── analyzers/
│   ├── style_classifier.py # Style detection
│   ├── fit_analyzer.py     # Fit assessment
│   ├── color_analyzer.py   # Color harmony
│   └── occasion_matcher.py # Occasion scoring
├── utils/
│   ├── image_processor.py  # Image preprocessing
│   ├── pose_detector.py    # Pose detection
│   └── report_generator.py # Report creation
└── output/                  # Analysis results
```

## 📝 Notes

- First run will download MediaPipe models (~50MB)
- Output reports saved as images in `output/` folder
- Webcam requires camera permissions

## 🎓 Learning Project

This is an educational/demonstration project showcasing:
- Computer vision techniques
- OpenCV image processing
- MediaPipe pose detection
- Color theory algorithms
- GUI development with Tkinter

---

**Created with ❤️ for learning and exploration!**
