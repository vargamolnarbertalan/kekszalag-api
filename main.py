#!/usr/bin/env python3
"""
Kékszalag API Parser - Main Entry Point

This is the main entry point for the Kékszalag API parser application.
It imports and runs the main application from the src package.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.main import main

if __name__ == "__main__":
    main()