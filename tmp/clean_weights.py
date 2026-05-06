import os
import shutil
from pathlib import Path

weights_dir = Path.home() / ".deepface" / "weights"

print(f"Targeting weights directory: {weights_dir}")

if weights_dir.exists():
    print(f"Deleting entire weights directory: {weights_dir}")
    try:
        shutil.rmtree(weights_dir)
        print("Successfully deleted weights directory.")
    except Exception as e:
        print(f"Failed to delete directory: {e}")
        # Try deleting files one by one if rmtree fails
        for f in weights_dir.glob("*"):
            try:
                f.unlink()
                print(f"Deleted file: {f.name}")
            except Exception as e2:
                print(f"Failed to delete {f.name}: {e2}")
else:
    print("Weights directory does not exist. Nothing to clear.")

print("Cleanup script finished.")
