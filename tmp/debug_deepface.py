import os
import sys
from pathlib import Path

# Monkeypatch for DeepFace/TF.keras compatibility
try:
    import tensorflow.keras
except ImportError:
    import tensorflow as tf
    if hasattr(tf, 'keras'):
        sys.modules['tensorflow.keras'] = tf.keras
    else:
        try:
            import keras
            sys.modules['tensorflow.keras'] = keras
        except ImportError:
            pass

from deepface import DeepFace

print("--- DeepFace Weight Location Debug ---")
home = str(Path.home())
deepface_home = os.path.join(home, ".deepface")
weights_folder = os.path.join(deepface_home, "weights")

print(f"Home directory: {home}")
print(f"Expected DeepFace home: {deepface_home}")
print(f"Weights directory: {weights_folder}")

if os.path.exists(weights_folder):
    print(f"Contents of {weights_folder}:")
    for f in os.listdir(weights_folder):
        size = os.path.getsize(os.path.join(weights_folder, f))
        print(f" - {f}: {size} bytes")
else:
    print(f"Weights directory DOES NOT EXIST.")

print("\n--- Attempting minimal model load test ---")
try:
    # Try MTCNN detector load
    from deepface.detectors import DetectorWrapper
    print("Testing MTCNN build...")
    # detector_backend='mtcnn'
    DetectorWrapper.build_model("mtcnn")
    print("MTCNN built successfully.")
except Exception as e:
    print(f"MTCNN Build FAILED: {str(e)}")

try:
    # Try Facenet load
    from deepface.models import ModelWrapper
    print("\nTesting Facenet build...")
    ModelWrapper.build_model("Facenet")
    print("Facenet built successfully.")
except Exception as e:
    print(f"Facenet Build FAILED: {str(e)}")
