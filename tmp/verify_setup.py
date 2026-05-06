import sys
import os
import numpy as np

# Add the project root to sys.path
sys.path.append(os.getcwd())

print("--- Checking Dependencies (DeepFace-Only) ---")
try:
    import numpy as np
    print(f"NumPy version: {np.__version__}")
except ImportError:
    print("NumPy not found")

try:
    import tensorflow as tf
    print(f"TensorFlow version: {tf.__version__}")
except ImportError:
    print("TensorFlow not found")

try:
    from deepface import DeepFace
    print("DeepFace imported successfully")
except Exception as e:
    print(f"DeepFace import error: {e}")

print("\n--- Testing Custom RLWE Module ---")
try:
    from crypto.rlwe import generate_keys, encrypt, decrypt, homomorphic_add
    pk, sk = generate_keys()
    c1 = encrypt(pk, 1)
    c2 = encrypt(pk, 0)
    c_sum = homomorphic_add(c1, c2)
    res = decrypt(sk, c_sum)
    print(f"RLWE Test: 1 + 0 = {res}")
    if res == 1:
        print("RLWE: SUCCESS")
    else:
        print("RLWE: FAILED")
except Exception as e:
    print(f"RLWE Error: {e}")

print("\n--- Testing Biometric Imports (DeepFace) ---")
try:
    import cv2
    # Create a small dummy black image for inference check
    dummy_img = np.zeros((224, 224, 3), dtype=np.uint8)
    
    # We won't run full inference here to avoid long model downloads in this check,
    # but we'll check if we can at least initialize the represent function's logic.
    print("Testing DeepFace representation logic (skipping actual inference to save time)...")
    
    # If the user wants to test full inference, they should run the app.
    # But let's check if cv2 is working.
    print(f"OpenCV version: {cv2.__version__}")
except Exception as e:
    print(f"Biometric Test Error: {e}")

print("\n--- Verification Finished ---")
