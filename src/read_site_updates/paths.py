import sys
from pathlib import Path


if "__compiled__" in globals():
    BASE_DIR = (
        Path(sys.argv[0]).resolve().parent
    )  # Directory of the compiled executable
else:
    BASE_DIR = Path.cwd()

PYTHON_DIR = Path(__file__).resolve().parent  # Directory of the current Python file
