import os
from pathlib import Path

preload_app = False

def on_starting(server):
    directory = os.environ.get("PROMETHEUS_MULTIPROC_DIR")
    if directory:
        for file in Path(directory).glob("*.db"):
            file.unlink()
