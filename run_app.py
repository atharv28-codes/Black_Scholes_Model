import subprocess
import sys
from pathlib import Path

# Find the main project folder
project_folder = Path(__file__).resolve().parent

# Locate app.py
app_file = project_folder / "app.py"

# Launch the Streamlit application
subprocess.run(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_file)
    ],
    cwd=project_folder
)