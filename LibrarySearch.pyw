"""Windowless double-click GUI launcher for Windows (uses pythonw.exe)."""
import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)
os.chdir(APP_DIR)

from ui.app import main

if __name__ == "__main__":
    main()
