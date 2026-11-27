"""
Configuration settings for Dermatrack AI.
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Model paths
DEFAULT_MODEL_PATH = os.path.join(BASE_DIR, "models", "weights", "best.pt")
BACKUP_MODEL_PATH = os.path.join(BASE_DIR, "yolov8n.pt")

# Inference hyperparameters
DEFAULT_CONF_THRESHOLD = 0.25
DEFAULT_IOU_THRESHOLD = 0.45
DEFAULT_IMG_SIZE = 640

# Clinical Acne Severity Thresholds (Based on Global Acne Grading System & Hayashi Criteria)
SEVERITY_THRESHOLDS = {
    "MILD": {"min_count": 1, "max_count": 5, "gags_range": (1, 18), "color": "#28a745"},
    "MODERATE": {"min_count": 6, "max_count": 20, "gags_range": (19, 30), "color": "#fd7e14"},
    "SEVERE": {"min_count": 21, "max_count": 50, "gags_range": (31, 38), "color": "#dc3545"},
    "VERY_SEVERE": {"min_count": 51, "max_count": 999, "gags_range": (39, 100), "color": "#6f42c1"}
}

# Facial Regional Multipliers for GAGS Calculation
# (Global Acne Grading System assigns anatomical weight factor)
REGIONAL_WEIGHTS = {
    "forehead": 2,
    "right_cheek": 2,
    "left_cheek": 2,
    "nose": 1,
    "chin": 1,
    "general": 1
}
