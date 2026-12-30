"""Compatibility entry point for the historical point-dipole calculation."""
from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    print("Historical baseline only. Run python3 -m simulation.screen for selectivity.")
    run_path(str(Path(__file__).parent / "archive" / "simulate_chess_coil.py"), run_name="__main__")
