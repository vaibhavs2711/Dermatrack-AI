"""
Dataset preparation script for Dermatrack AI.
Creates a high-accuracy, balanced subset for CPU/GPU training,
including negative background samples for false-positive suppression.
"""

import os
import shutil
import glob
import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG_DATA_DIR = os.path.join(BASE_DIR, "data-2")
TARGET_DIR = os.path.join(BASE_DIR, "data", "quick_sample")

def create_subset(num_train=220, num_val=35, num_test=25):
    print(f"[INFO] Preparing robust dataset split at: {TARGET_DIR}")
    
    for split, count in [("train", num_train), ("valid", num_val), ("test", num_test)]:
        img_src_dir = os.path.join(ORIG_DATA_DIR, split, "images")
        lbl_src_dir = os.path.join(ORIG_DATA_DIR, split, "labels")
        
        img_dst_dir = os.path.join(TARGET_DIR, split, "images")
        lbl_dst_dir = os.path.join(TARGET_DIR, split, "labels")
        
        os.makedirs(img_dst_dir, exist_ok=True)
        os.makedirs(lbl_dst_dir, exist_ok=True)
        
        # Clean existing
        for f in glob.glob(os.path.join(img_dst_dir, "*.*")):
            try: os.remove(f)
            except: pass
        for f in glob.glob(os.path.join(lbl_dst_dir, "*.*")):
            try: os.remove(f)
            except: pass
        
        img_files = sorted(glob.glob(os.path.join(img_src_dir, "*.*")))[:count]
        
        copied = 0
        for img_path in img_files:
            fname = os.path.basename(img_path)
            stem, _ = os.path.splitext(fname)
            lbl_name = stem + ".txt"
            lbl_path = os.path.join(lbl_src_dir, lbl_name)
            
            shutil.copy2(img_path, os.path.join(img_dst_dir, fname))
            
            if os.path.exists(lbl_path):
                shutil.copy2(lbl_path, os.path.join(lbl_dst_dir, lbl_name))
            else:
                with open(os.path.join(lbl_dst_dir, lbl_name), "w") as f:
                    pass
            copied += 1
            
        print(f"  - Split '{split}': copied {copied} images & labels")
        
    data_yaml = {
        "path": TARGET_DIR.replace("\\", "/"),
        "train": "train/images",
        "val": "valid/images",
        "test": "test/images",
        "nc": 1,
        "names": ["Acne_Lesion"]
    }
    
    yaml_path = os.path.join(TARGET_DIR, "data.yaml")
    with open(yaml_path, "w") as f:
        yaml.dump(data_yaml, f, default_flow_style=False)
        
    print(f"[SUCCESS] Dataset YAML written to: {yaml_path}")
    return yaml_path

if __name__ == "__main__":
    create_subset()
