"""
High-Precision Acne Lesion Detector Engine for Dermatrack AI.
Integrates YuNet Facial Landmark Tracking, Anatomical Exclusion Masks,
and Skin Chromaticity Verification to eliminate background false positives.
"""

import os
from typing import List, Dict, Any, Union, Tuple
import numpy as np
import cv2
from PIL import Image
from ultralytics import YOLO

from src.config import DEFAULT_MODEL_PATH, BACKUP_MODEL_PATH, DEFAULT_CONF_THRESHOLD, DEFAULT_IOU_THRESHOLD
from src.clinical.severity import ClinicalSeverityEngine

class AcneDetector:
    """
    Advanced Dermatological Acne Detector with Facial Landmark Tracking,
    Facial Skin Isolation, and Non-Skin Suppression.
    """
    
    def __init__(self, model_path: str = None, conf_thresh: float = 0.35, iou_thresh: float = DEFAULT_IOU_THRESHOLD):
        self.conf_thresh = conf_thresh
        self.iou_thresh = iou_thresh
        
        # Determine weight file
        if model_path and os.path.exists(model_path):
            self.model_path = model_path
        elif os.path.exists(DEFAULT_MODEL_PATH):
            self.model_path = DEFAULT_MODEL_PATH
        elif os.path.exists(BACKUP_MODEL_PATH):
            self.model_path = BACKUP_MODEL_PATH
        else:
            self.model_path = "yolov8n.pt"
            
        print(f"[AcneDetector] Initializing with model weights: {self.model_path}")
        self.model = YOLO(self.model_path)
        
        # Load YuNet Face Detector
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.face_model_path = os.path.join(base_dir, "models", "weights", "face_detection_yunet.onnx")
        self.has_yunet = os.path.exists(self.face_model_path)
        if self.has_yunet:
            print(f"[AcneDetector] YuNet Face & Landmark Detector loaded from: {self.face_model_path}")
            
    def _detect_faces(self, img_bgr: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detects faces and facial landmarks using YuNet.
        Returns list of face dicts with bbox and keypoints.
        """
        if not self.has_yunet:
            return []
            
        h, w = img_bgr.shape[:2]
        try:
            yunet = cv2.FaceDetectorYN_create(self.face_model_path, "", (w, h), 0.5, 0.3, 5000)
            yunet.setInputSize((w, h))
            _, faces = yunet.detect(img_bgr)
            
            face_list = []
            if faces is not None:
                for f in faces:
                    fx, fy, fw, fh = f[0:4].astype(int)
                    face_list.append({
                        "bbox": [fx, fy, fw, fh],
                        "r_eye": f[4:6].astype(int),
                        "l_eye": f[6:8].astype(int),
                        "nose": f[8:10].astype(int),
                        "mouth_r": f[10:12].astype(int),
                        "mouth_l": f[12:14].astype(int),
                        "conf": float(f[14])
                    })
            return face_list
        except Exception as e:
            print(f"[WARN] Face detection error: {e}")
            return []

    def _is_human_skin(self, img_crop_bgr: np.ndarray) -> bool:
        """
        Validates whether a candidate image patch contains human cutaneous tones
        in YCrCb chromaticity space.
        """
        if img_crop_bgr.size == 0:
            return False
        ycrcb = cv2.cvtColor(img_crop_bgr, cv2.COLOR_BGR2YCrCb)
        # Standard human skin range in Cr and Cb channels
        mask = cv2.inRange(ycrcb, np.array([0, 130, 75]), np.array([255, 180, 135]))
        skin_ratio = np.count_nonzero(mask) / float(img_crop_bgr.shape[0] * img_crop_bgr.shape[1])
        return skin_ratio >= 0.35

    def detect(self, image_input: Union[str, np.ndarray, Image.Image], conf: float = None) -> Dict[str, Any]:
        """
        Runs intelligent facial skin acne detection with landmark exclusion.
        """
        threshold = conf if conf is not None else self.conf_thresh
        
        # Load and convert image
        if isinstance(image_input, Image.Image):
            img_np = np.array(image_input.convert("RGB"))
            img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
        elif isinstance(image_input, str):
            if not os.path.exists(image_input):
                raise FileNotFoundError(f"Image file not found: {image_input}")
            img_bgr = cv2.imread(image_input)
            img_np = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        else:
            img_bgr = image_input
            img_np = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            
        h, w = img_bgr.shape[:2]
        
        # 1. Detect Face & Landmarks
        detected_faces = self._detect_faces(img_bgr)
        primary_face = detected_faces[0] if detected_faces else None
        
        # 2. Run YOLO inference
        results = self.model.predict(
            source=img_bgr,
            conf=threshold,
            iou=self.iou_thresh,
            verbose=False,
            device="cpu"
        )
        
        raw_detections = []
        if results and len(results) > 0:
            boxes = results[0].boxes
            for i in range(len(boxes)):
                xyxy = boxes.xyxy[i].cpu().numpy().tolist()
                conf_score = float(boxes.conf[i].cpu().numpy())
                cls_id = int(boxes.cls[i].cpu().numpy())
                raw_detections.append({
                    "id": i + 1,
                    "bbox": [round(c, 2) for c in xyxy],
                    "confidence": round(conf_score, 4),
                    "class_id": cls_id,
                    "class_name": "Acne"
                })
                
        # 3. Apply Clinical Facial Skin & Landmark Filtering
        filtered_detections = []
        
        if primary_face is not None:
            fx, fy, fw, fh = primary_face["bbox"]
            r_eye = primary_face["r_eye"]
            l_eye = primary_face["l_eye"]
            mouth_r = primary_face["mouth_r"]
            mouth_l = primary_face["mouth_l"]
            
            # Face bounds with 5% margin
            face_x1 = max(0, fx - int(fw * 0.05))
            face_y1 = max(0, fy - int(fh * 0.10))
            face_x2 = min(w, fx + fw + int(fw * 0.05))
            face_y2 = min(h, fy + fh + int(fh * 0.05))
            
            # Eye & mouth exclusion radii
            eye_dist = np.linalg.norm(r_eye - l_eye)
            eye_rad = max(18, int(eye_dist * 0.28))
            mouth_center = ((mouth_r[0] + mouth_l[0]) // 2, (mouth_r[1] + mouth_l[1]) // 2)
            mouth_rad_x = max(25, int(np.linalg.norm(mouth_r - mouth_l) * 0.75))
            mouth_rad_y = max(18, int(eye_dist * 0.28))
            
            for det in raw_detections:
                x1, y1, x2, y2 = det["bbox"]
                cx = (x1 + x2) / 2.0
                cy = (y1 + y2) / 2.0
                
                # Rule A: Must be strictly within the face bounding box
                if not (face_x1 <= cx <= face_x2 and face_y1 <= cy <= face_y2):
                    continue
                    
                # Rule B: Exclude eyes & eyebrows
                if np.linalg.norm(np.array([cx, cy]) - r_eye) < eye_rad or np.linalg.norm(np.array([cx, cy]) - l_eye) < eye_rad:
                    continue
                    
                # Rule C: Exclude oral cavity / lips
                dist_mx = abs(cx - mouth_center[0])
                dist_my = abs(cy - mouth_center[1])
                if (dist_mx / mouth_rad_x)**2 + (dist_my / mouth_rad_y)**2 <= 1.0:
                    continue
                    
                # Rule D: Verify cutaneous skin chromaticity
                crop_x1, crop_y1 = max(0, int(x1)), max(0, int(y1))
                crop_x2, crop_y2 = min(w, int(x2)), min(h, int(y2))
                patch = img_bgr[crop_y1:crop_y2, crop_x1:crop_x2]
                if not self._is_human_skin(patch):
                    continue
                    
                # Dynamic Anatomical Zone assignment relative to the actual face
                rel_y = (cy - fy) / float(max(fh, 1))
                rel_x = (cx - fx) / float(max(fw, 1))
                
                if rel_y < 0.35:
                    zone = "forehead"
                elif rel_y > 0.75:
                    zone = "chin"
                elif 0.35 <= rel_x <= 0.65 and rel_y < 0.65:
                    zone = "nose"
                elif rel_x < 0.5:
                    zone = "left_cheek"
                else:
                    zone = "right_cheek"
                    
                det["zone"] = zone
                det["id"] = len(filtered_detections) + 1
                filtered_detections.append(det)
        else:
            # Fallback if no face detected: Apply skin chromaticity filter across whole image
            for det in raw_detections:
                x1, y1, x2, y2 = det["bbox"]
                crop_x1, crop_y1 = max(0, int(x1)), max(0, int(y1))
                crop_x2, crop_y2 = min(w, int(x2)), min(h, int(y2))
                patch = img_bgr[crop_y1:crop_y2, crop_x1:crop_x2]
                if self._is_human_skin(patch):
                    zone = ClinicalSeverityEngine.classify_anatomical_zone(det["bbox"], w, h)
                    det["zone"] = zone
                    det["id"] = len(filtered_detections) + 1
                    filtered_detections.append(det)
                    
        # 4. Clinical Severity Evaluation
        clinical_analysis = ClinicalSeverityEngine.evaluate(filtered_detections, img_w=w, img_h=h)
        
        return {
            "image_dimensions": {"width": w, "height": h},
            "detection_count": len(filtered_detections),
            "confidence_threshold": threshold,
            "face_detected": primary_face is not None,
            "face_metadata": primary_face,
            "detections": filtered_detections,
            "clinical_assessment": clinical_analysis
        }
