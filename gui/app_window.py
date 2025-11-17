import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
from analyzers.style_classifier import StyleClassifier
from analyzers.fit_analyzer import FitAnalyzer
from analyzers.color_analyzer import ColorAnalyzer
from analyzers.occasion_matcher import OccasionMatcher
from utils.image_processor import ImageProcessor
from utils.pose_detector import PoseDetector
from utils.report_generator import ReportGenerator

class OutfitAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Outfit Analyzer")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize components
        self.image_processor = ImageProcessor()
        self.pose_detector = PoseDetector()
        self.style_classifier = StyleClassifier()
        self.fit_analyzer = FitAnalyzer()
        self.color_analyzer = ColorAnalyzer()
        self.occasion_matcher = OccasionMatcher()
        self.report_generator = ReportGenerator()
        
        self.current_image = None
        self.current_image_path = None
        self.analysis_results = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🎨 AI Outfit Analyzer",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Image display
        left_panel = tk.Frame(main_container, bg='white', relief=tk.RAISED, borderwidth=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Image canvas
        self.image_label = tk.Label(left_panel, bg='white', text="No image loaded", 
                                    font=('Arial', 14), fg='gray')
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Button panel
        button_frame = tk.Frame(left_panel, bg='white')
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        btn_style = {
            'font': ('Arial', 11, 'bold'),
            'height': 2,
            'cursor': 'hand2'
        }
        
        self.upload_btn = tk.Button(
            button_frame,
            text="📁 Upload Image",
            command=self.upload_image,
            bg='#3498db',
            fg='white',
            **btn_style
        )
        self.upload_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        self.webcam_btn = tk.Button(
            button_frame,
            text="📷 Use Webcam",
            command=self.capture_webcam,
            bg='#9b59b6',
            fg='white',
            **btn_style
        )
        self.webcam_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        self.analyze_btn = tk.Button(
            button_frame,
            text="🔍 Analyze Outfit",
            command=self.analyze_outfit,
            bg='#27ae60',
            fg='white',
            state=tk.DISABLED,
            **btn_style
        )
        self.analyze_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        # Right panel - Results
        right_panel = tk.Frame(main_container, bg='white', relief=tk.RAISED, borderwidth=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        results_title = tk.Label(
            right_panel,
            text="Analysis Results",
            font=('Arial', 16, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        results_title.pack(pady=10)
        
        # Scrollable results area
        canvas = tk.Canvas(right_panel, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=canvas.yview)
        self.results_frame = tk.Frame(canvas, bg='white')
        
        self.results_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.results_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Initial message
        self.show_initial_message()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg='#34495e',
            fg='white',
            font=('Arial', 10),
            anchor=tk.W
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def show_initial_message(self):
        """Show welcome message"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        welcome_text = tk.Label(
            self.results_frame,
            text="👋 Welcome!\n\nUpload an image or capture from webcam\nto start analyzing outfits.",
            font=('Arial', 12),
            bg='white',
            fg='#7f8c8d',
            justify=tk.CENTER
        )
        welcome_text.pack(pady=50)
    
    def upload_image(self):
        """Upload image from file"""
        file_path = filedialog.askopenfilename(
            title="Select Outfit Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.load_image(file_path)
    
    def capture_webcam(self):
        """Capture image from webcam"""
        self.status_var.set("Opening webcam...")
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            messagebox.showerror("Error", "Could not access webcam!")
            self.status_var.set("Ready")
            return
        
        # Capture window
        capture_window = tk.Toplevel(self.root)
        capture_window.title("Webcam Capture")
        capture_window.geometry("800x600")
        
        video_label = tk.Label(capture_window)
        video_label.pack(pady=10)
        
        def update_frame():
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                img = img.resize((640, 480), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                video_label.config(image=photo)
                video_label.image = photo
                video_label.after(10, update_frame)
        
        def capture():
            ret, frame = cap.read()
            if ret:
                # Save temporary image
                temp_path = "output/webcam_capture.jpg"
                os.makedirs("output", exist_ok=True)
                cv2.imwrite(temp_path, frame)
                cap.release()
                capture_window.destroy()
                self.load_image(temp_path)
        
        def close():
            cap.release()
            capture_window.destroy()
            self.status_var.set("Ready")
        
        btn_frame = tk.Frame(capture_window)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="📸 Capture", command=capture, 
                 bg='#27ae60', fg='white', font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="❌ Close", command=close,
                 bg='#e74c3c', fg='white', font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(side=tk.LEFT, padx=5)
        
        update_frame()
        self.status_var.set("Webcam active - Position yourself and click Capture")
    
    def load_image(self, image_path):
        """Load and display image"""
        try:
            self.current_image = cv2.imread(image_path)
            if self.current_image is None:
                raise ValueError("Could not load image")
            
            self.current_image_path = image_path
            
            # Display image
            display_image = self.image_processor.resize_for_display(
                self.current_image, max_width=600, max_height=600
            )
            img_rgb = cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)
            photo = ImageTk.PhotoImage(img_pil)
            
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo
            
            self.analyze_btn.config(state=tk.NORMAL)
            self.status_var.set(f"Image loaded: {os.path.basename(image_path)}")
            
            # Clear previous results
            self.show_initial_message()
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {str(e)}")
            self.status_var.set("Error loading image")
    
    def analyze_outfit(self):
        """Perform complete outfit analysis"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first!")
            return
        
        self.status_var.set("Analyzing outfit... Please wait...")
        self.analyze_btn.config(state=tk.DISABLED)
        self.root.update()
        
        try:
            # Preprocess image
            processed_image = self.image_processor.preprocess(self.current_image)
            
            # Detect pose
            pose_data = self.pose_detector.detect(processed_image)
            
            # Perform analyses
            style_results = self.style_classifier.classify(processed_image)
            fit_results = self.fit_analyzer.analyze(processed_image, pose_data)
            color_results = self.color_analyzer.analyze(processed_image)
            occasion_results = self.occasion_matcher.match(
                style_results, fit_results, color_results
            )
            
            # Compile results
            self.analysis_results = {
                'style': style_results,
                'fit': fit_results,
                'color': color_results,
                'occasions': occasion_results,
                'pose_detected': pose_data is not None
            }
            
            # Display results
            self.display_results()
            
            # Generate and save report
            report_path = self.report_generator.generate(
                self.current_image,
                self.analysis_results
            )
            
            self.status_var.set(f"Analysis complete! Report saved: {report_path}")
            messagebox.showinfo("Success", 
                              f"Analysis complete!\n\nReport saved to:\n{report_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Analysis failed: {str(e)}")
            self.status_var.set("Analysis failed")
        
        finally:
            self.analyze_btn.config(state=tk.NORMAL)
    
    def display_results(self):
        """Display analysis results in the UI"""
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        results = self.analysis_results
        
        # Style Classification
        self.add_result_section("🎭 Style Classification", 
                               results['style']['primary_style'],
                               results['style']['confidence'],
                               results['style']['description'])
        
        # Fit Assessment
        self.add_result_section("👔 Fit Assessment",
                               results['fit']['overall_rating'],
                               results['fit']['score'],
                               results['fit']['details'])
        
        # Color Harmony
        self.add_result_section("🎨 Color Harmony",
                               results['color']['harmony_type'],
                               results['color']['harmony_score'],
                               results['color']['description'])
        
        # Top Occasions
        occasions_text = "\n".join([
            f"{i+1}. {occ['name']}: {occ['score']}/100"
            for i, occ in enumerate(results['occasions'][:5])
        ])
        self.add_result_section("📅 Best Occasions",
                               "Top 5 Matches",
                               None,
                               occasions_text)
    
    def add_result_section(self, title, value, score, description):
        """Add a result section to the display"""
        frame = tk.Frame(self.results_frame, bg='white', relief=tk.GROOVE, borderwidth=1)
        frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            frame,
            text=title,
            font=('Arial', 13, 'bold'),
            bg='white',
            fg='#2c3e50',
            anchor=tk.W
        )
        title_label.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        # Value
        value_label = tk.Label(
            frame,
            text=value,
            font=('Arial', 12),
            bg='white',
            fg='#27ae60',
            anchor=tk.W
        )
        value_label.pack(fill=tk.X, padx=10)
        
        # Score bar if applicable
        if score is not None:
            score_frame = tk.Frame(frame, bg='white')
            score_frame.pack(fill=tk.X, padx=10, pady=5)
            
            score_label = tk.Label(
                score_frame,
                text=f"Score: {score}/100",
                font=('Arial', 10),
                bg='white',
                fg='#34495e'
            )
            score_label.pack(anchor=tk.W)
            
            # Progress bar
            progress = ttk.Progressbar(
                score_frame,
                length=300,
                mode='determinate',
                value=score
            )
            progress.pack(fill=tk.X, pady=5)
        
        # Description
        desc_label = tk.Label(
            frame,
            text=description,
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d',
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=400
        )
        desc_label.pack(fill=tk.X, padx=10, pady=(5, 10))
