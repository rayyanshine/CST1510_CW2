import subprocess
import sys
from pathlib import Path

folder = Path(__file__).parent
subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"], cwd=folder)
