# src/composition_root.py

"""
Streamlit entry point:
python -m streamlit run src/composition_root/composition_root.py.
"""

from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]

print()
print()
print(PROJECT_ROOT)
print()
print()



if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.auth_firebase.gui.streamlit.app import run_app

if __name__ == "__main__":
    run_app(
        project_root=PROJECT_ROOT,
        favicon_path_file=None,
    )
