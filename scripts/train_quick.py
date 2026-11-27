"""
Training script for DermaScan AI.
Trains a lightweight YOLOv8 nano model on acne lesions with transfer learning.
Designed for rapid convergence and immediate verification.
"""

import os
import json
import shutil
from ultralytics import YOLO

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_YAML = os.path.join(BASE_DIR, "data", "quick_sample", "data.yaml")
MODELS_DIR = os.path.join(BASE_DIR, "models")
WEIGHTS_DIR = os.path.join(MODELS_DIR, "weights")
METRICS_DIR = os.path.join(MODELS_DIR, "metrics")

os.makedirs(WEIGHTS_DIR, exist_ok=True)
os.makedirs(METRICS_DIR, exist_ok=True)

def train_lightweight(epochs=3, imgsz=320, batch=16):
    print("=" * 60)
    print("DERMASCAN AI: LIGHTWEIGHT MODEL TRAINING PIPELINE")
    print(f"Data config: {DATA_YAML}")
    print(f"Epochs: {epochs} | Image size: {imgsz} | Batch size: {batch}")
    print("=" * 60)
    
    # Initialize base YOLOv8 nano model
    model = YOLO("yolov8n.pt")
    
    # Train model
    results = model.train(
        data=DATA_YAML,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        workers=0,  # Safe for Windows multi-threading
        project=os.path.join(MODELS_DIR, "runs"),
        name="derma_quick",
        exist_ok=True,
        verbose=True,
        device="cpu"
    )
    
    # Locate best.pt
    run_dir = os.path.join(MODELS_DIR, "runs", "derma_quick")
    trained_best = os.path.join(run_dir, "weights", "best.pt")
    target_best = os.path.join(WEIGHTS_DIR, "best.pt")
    
    if os.path.exists(trained_best):
        shutil.copy2(trained_best, target_best)
        print(f"[SUCCESS] Trained weights saved to: {target_best}")
    else:
        # Fallback to last.pt or base
        last_pt = os.path.join(run_dir, "weights", "last.pt")
        if os.path.exists(last_pt):
            shutil.copy2(last_pt, target_best)
            print(f"[SUCCESS] Trained weights saved (last.pt): {target_best}")
            
    # Copy base weights too for benchmarking
    base_target = os.path.join(WEIGHTS_DIR, "yolov8n.pt")
    if os.path.exists("yolov8n.pt") and not os.path.exists(base_target):
        shutil.copy2("yolov8n.pt", base_target)
        
    # Validation evaluation
    val_metrics = model.val(data=DATA_YAML, split="test", imgsz=imgsz, device="cpu")
    
    # Extract metrics summary
    summary = {
        "model_architecture": "YOLOv8 Nano (Fine-tuned)",
        "num_classes": 1,
        "class_name": "Acne_Lesion",
        "epochs_trained": epochs,
        "imgsz": imgsz,
        "precision": float(val_metrics.box.mp),
        "recall": float(val_metrics.box.mr),
        "mAP50": float(val_metrics.box.map50),
        "mAP50_95": float(val_metrics.box.map),
        "fitness": float(val_metrics.fitness)
    }
    
    summary_path = os.path.join(METRICS_DIR, "training_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=4)
        
    print("\n[VALIDATION SUMMARY]")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"[SUCCESS] Metrics recorded in: {summary_path}")
    print("=" * 60)
    return summary

if __name__ == "__main__":
    train_lightweight(epochs=3, imgsz=320, batch=16)
