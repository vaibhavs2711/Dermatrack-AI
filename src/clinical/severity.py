"""
Clinical Severity Assessment Engine for DermaScan AI.
Implements the Global Acne Grading System (GAGS) and Hayashi Clinical Severity Scale.
"""

from typing import Dict, List, Any
import numpy as np

class ClinicalSeverityEngine:
    """
    Computes clinical severity metrics from detected acne lesions.
    Supports GAGS (Global Acne Grading System) and Hayashi Scale.
    """
    
    @staticmethod
    def classify_anatomical_zone(bbox: List[float], img_w: int, img_h: int) -> str:
        """
        Classifies the bounding box location into facial anatomical regions
        based on standardized facial geometric heuristics.
        bbox format: [x1, y1, x2, y2]
        """
        cx = (bbox[0] + bbox[2]) / 2.0 / img_w
        cy = (bbox[1] + bbox[3]) / 2.0 / img_h
        
        # Upper third: Forehead
        if cy < 0.38:
            return "forehead"
        # Lower quarter: Chin
        elif cy > 0.72:
            return "chin"
        # Middle third: Nose or Cheeks
        else:
            if 0.38 <= cx <= 0.62 and cy < 0.68:
                return "nose"
            elif cx < 0.5:
                return "left_cheek"
            else:
                return "right_cheek"

    @classmethod
    def evaluate(cls, detections: List[Dict[str, Any]], img_w: int, img_h: int) -> Dict[str, Any]:
        """
        Calculates complete dermatological assessment for a set of detections.
        """
        total_count = len(detections)
        regional_counts = {
            "forehead": 0,
            "left_cheek": 0,
            "right_cheek": 0,
            "nose": 0,
            "chin": 0
        }
        
        for det in detections:
            zone = cls.classify_anatomical_zone(det["bbox"], img_w, img_h)
            regional_counts[zone] = regional_counts.get(zone, 0) + 1
            det["zone"] = zone
            
        # Compute GAGS Score
        # Regional Factor: Forehead=2, Right Cheek=2, Left Cheek=2, Nose=1, Chin=1
        # Severity Grade per region (0: none, 1: >=1 lesion, 2: >=3, 3: >=6)
        def get_grade(cnt):
            if cnt == 0: return 0
            if cnt <= 2: return 1
            if cnt <= 5: return 2
            return 3

        gags_score = (
            2 * get_grade(regional_counts["forehead"]) +
            2 * get_grade(regional_counts["right_cheek"]) +
            2 * get_grade(regional_counts["left_cheek"]) +
            1 * get_grade(regional_counts["nose"]) +
            1 * get_grade(regional_counts["chin"])
        )

        # Determine Clinical Severity Category (Hayashi & GAGS Combined)
        if total_count == 0:
            severity = "CLEAR / NORMAL"
            severity_code = 0
            description = "No significant inflammatory or comedonal acne lesions detected."
            color = "#198754"
        elif total_count <= 5 or gags_score <= 6:
            severity = "MILD"
            severity_code = 1
            description = "Occasional superficial comedones or papules with minimal erythema."
            color = "#20c997"
        elif total_count <= 20 or gags_score <= 18:
            severity = "MODERATE"
            severity_code = 2
            description = "Prominent inflammatory papules and superficial pustules across multiple facial zones."
            color = "#fd7e14"
        elif total_count <= 40 or gags_score <= 30:
            severity = "SEVERE"
            severity_code = 3
            description = "Widespread inflammatory pustules, papules, and early nodular lesion formations."
            color = "#dc3545"
        else:
            severity = "VERY SEVERE / CYSTIC"
            severity_code = 4
            description = "Extensive confluent nodulocystic lesions, high density with severe inflammation and scarring risk."
            color = "#6f42c1"

        avg_confidence = float(np.mean([d["confidence"] for d in detections])) if detections else 0.0

        return {
            "total_lesions": total_count,
            "severity_level": severity,
            "severity_code": severity_code,
            "gags_score": gags_score,
            "gags_scale_max": 24,
            "severity_description": description,
            "color_hex": color,
            "regional_distribution": regional_counts,
            "mean_confidence": round(avg_confidence, 4)
        }
