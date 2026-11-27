"""
Clinical Visualization & Diagnostic Overlay Module for Dermatrack AI.
Renders precise lesion bounding boxes, facial tracking boundaries,
and patient diagnostic HUD status panels.
"""

from typing import List, Dict, Any, Union
import cv2
import numpy as np
from PIL import Image

class ClinicalVisualizer:
    """
    Renders professional clinical overlays, facial tracking contours,
    and Gaussian heatmaps on facial imagery.
    """
    
    @staticmethod
    def draw_detections(
        img_input: Union[np.ndarray, Image.Image],
        detections: List[Dict[str, Any]],
        clinical_assessment: Dict[str, Any] = None,
        face_metadata: Dict[str, Any] = None,
        show_zones: bool = True
    ) -> np.ndarray:
        """
        Draws bounding boxes, facial tracking frame, and summary header on the image.
        """
        if isinstance(img_input, Image.Image):
            img = np.array(img_input.convert("RGB"))
        else:
            img = img_input.copy()
                
        h, w = img.shape[:2]
        
        # 1. Draw Facial Tracking Boundary & Anatomical Zones if Face Metadata Available
        if face_metadata and show_zones:
            fx, fy, fw, fh = face_metadata["bbox"]
            overlay = img.copy()
            
            # Draw sleek rounded facial tracking rectangle
            cv2.rectangle(overlay, (fx, fy), (fx + fw, fy + fh), (0, 210, 255), 2, cv2.LINE_AA)
            cv2.putText(overlay, "Face Track", (fx + 5, max(15, fy - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 210, 255), 1, cv2.LINE_AA)
            
            # Forehead division (top 35% of face)
            y_forehead = int(fy + fh * 0.35)
            cv2.line(overlay, (fx, y_forehead), (fx + fw, y_forehead), (255, 200, 0), 1, cv2.LINE_AA)
            
            # Chin division (bottom 25% of face)
            y_chin = int(fy + fh * 0.75)
            cv2.line(overlay, (fx, y_chin), (fx + fw, y_chin), (0, 200, 255), 1, cv2.LINE_AA)
            
            # Nose region box
            nx1 = int(fx + fw * 0.35)
            nx2 = int(fx + fw * 0.65)
            cv2.rectangle(overlay, (nx1, y_forehead), (nx2, y_chin), (180, 255, 100), 1, cv2.LINE_AA)
            
            # Alpha blend overlay with 30% transparency
            img = cv2.addWeighted(overlay, 0.35, img, 0.65, 0)
            
        elif show_zones and not face_metadata:
            # Fallback subtle zone guides if no face detected
            overlay = img.copy()
            cv2.line(overlay, (0, int(h * 0.35)), (w, int(h * 0.35)), (255, 200, 0), 1, cv2.LINE_AA)
            cv2.line(overlay, (0, int(h * 0.75)), (w, int(h * 0.75)), (0, 200, 255), 1, cv2.LINE_AA)
            img = cv2.addWeighted(overlay, 0.25, img, 0.75, 0)
            
        # 2. Draw Validated Acne Lesions
        box_color = (235, 52, 79)  # Medical crimson / vivid coral
        
        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
            conf = det.get("confidence", 0.0)
            zone_name = det.get("zone", "acne").capitalize()
            
            # Draw bounding box
            cv2.rectangle(img, (x1, y1), (x2, y2), box_color, 2, cv2.LINE_AA)
            
            # Text badge
            badge_text = f"{zone_name} {int(conf * 100)}%"
            font_scale = 0.42
            thickness = 1
            (tw, th), _ = cv2.getTextSize(badge_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            
            by1 = max(0, y1 - th - 6)
            by2 = y1
            bx2 = min(w, x1 + tw + 6)
            cv2.rectangle(img, (x1, by1), (bx2, by2), box_color, -1)
            cv2.putText(img, badge_text, (x1 + 3, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)
            
        # 3. Draw Top Clinical Diagnostic HUD Banner
        if clinical_assessment:
            banner_h = 44
            banner = np.zeros((banner_h, w, 3), dtype=np.uint8)
            banner[:] = (25, 30, 42)  # Dark slate navy
            
            sev_level = clinical_assessment.get("severity_level", "NORMAL")
            total_cnt = clinical_assessment.get("total_lesions", len(detections))
            gags = clinical_assessment.get("gags_score", 0)
            
            text_left = f"Dermatrack AI | Lesions: {total_cnt} | GAGS: {gags}"
            text_right = f"Severity: {sev_level}"
            
            # Determine color for severity tag
            if "CLEAR" in sev_level or "NORMAL" in sev_level:
                sev_color = (100, 240, 150)
            elif "MILD" in sev_level:
                sev_color = (120, 220, 255)
            elif "MODERATE" in sev_level:
                sev_color = (255, 180, 80)
            else:
                sev_color = (255, 100, 100)
                
            cv2.putText(banner, text_left, (15, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(banner, text_right, (max(w - 260, 200), 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, sev_color, 2, cv2.LINE_AA)
            
            img = np.vstack([banner, img])
            
        return img

    @staticmethod
    def generate_heatmap(img_input: Union[np.ndarray, Image.Image], detections: List[Dict[str, Any]]) -> np.ndarray:
        """
        Creates a Gaussian density lesion heatmap overlaid on the source image.
        """
        if isinstance(img_input, Image.Image):
            base_img = np.array(img_input.convert("RGB"))
        else:
            base_img = img_input.copy()
            
        h, w = base_img.shape[:2]
        density_map = np.zeros((h, w), dtype=np.float32)
        
        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            radius = max(15, (x2 - x1 + y2 - y1) // 2)
            
            y_grid, x_grid = np.ogrid[:h, :w]
            dist_sq = (x_grid - cx) ** 2 + (y_grid - cy) ** 2
            blob = np.exp(-dist_sq / (2.0 * (radius ** 2)))
            density_map += blob
            
        if np.max(density_map) > 0:
            density_map = (density_map / np.max(density_map)) * 255.0
        density_map = density_map.astype(np.uint8)
        
        heatmap_colored = cv2.applyColorMap(density_map, cv2.COLORMAP_JET)
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        
        blend = cv2.addWeighted(base_img, 0.65, heatmap_colored, 0.35, 0)
        return blend
