import sys
from pathlib import Path

if "__compiled__" in globals():
    BASE_DIR = (
        Path(sys.argv[0]).resolve().parent
    )  # Directory of the compiled executable
else:
    BASE_DIR = Path.cwd()

PACKAGE_DIR = Path(__file__).resolve().parent
