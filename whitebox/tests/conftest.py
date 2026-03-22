"""Configure pytest to add the moneypoly package to the Python path."""
import sys
from pathlib import Path

# Add the code directory to Python path so we can import moneypoly modules
code_dir = Path(__file__).parent.parent / "code"
sys.path.insert(0, str(code_dir))
