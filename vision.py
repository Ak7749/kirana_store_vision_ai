"""vision.py
Simple OpenCV image processing helpers.
"""

from __future__ import annotations

from typing import Dict

import cv2
import numpy as np


def load_image(uploaded_file) -> np.ndarray:
    """Load an uploaded image into an OpenCV image array (BGR format)."""
    if hasattr(uploaded_file, "getvalue"):
        raw_bytes = uploaded_file.getvalue()
    else:
        uploaded_file.seek(0)
        raw_bytes = uploaded_file.read()

    file_bytes = np.asarray(bytearray(raw_bytes), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid image file. Please upload a valid image.")

    return image


def extract_features(image: np.ndarray) -> Dict[str, float]:
    """Return brightness and edge density from an OpenCV image.

    Steps:
    1. Convert to grayscale
    2. Compute brightness as mean pixel value
    3. Run Canny edge detector
    4. Compute edge density = edge pixels / total pixels
    """
    # Convert color image (BGR) to grayscale.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Brightness is the average intensity of grayscale pixels.
    brightness = float(np.mean(gray))

    # Detect edges. Pixels with edges are 255, others are 0.
    edges = cv2.Canny(gray, threshold1=100, threshold2=200)

    # Count edge pixels and divide by total pixels.
    edge_pixels = np.count_nonzero(edges)
    total_pixels = edges.size
    edge_density = float(edge_pixels / total_pixels) if total_pixels else 0.0

    return {
        "brightness": brightness,
        "edge_density": edge_density,
    }
