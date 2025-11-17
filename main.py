#!/usr/bin/env python3
"""
AI Outfit Analyzer - Main Entry Point
"""

import tkinter as tk
from gui.app_window import OutfitAnalyzerGUI

def main():
    """Initialize and run the application"""
    root = tk.Tk()
    app = OutfitAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
