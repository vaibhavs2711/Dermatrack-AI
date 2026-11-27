"""
Comprehensive Unit Tests for DermaScan AI.
Tests detection, clinical severity calculation, and recommendation logic.
"""

import unittest
import os
import numpy as np
from PIL import Image

from src.config import DEFAULT_MODEL_PATH
from src.core.detector import AcneDetector
from src.clinical.severity import ClinicalSeverityEngine
from src.clinical.recommender import ClinicalRecommender
from src.core.visualizer import ClinicalVisualizer

class TestDermaScanAI(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.detector = AcneDetector()
        
    def test_model_loading(self):
        self.assertIsNotNone(self.detector.model)
        
    def test_anatomical_zone_classification(self):
        # Image dimensions 1000x1000
        # Forehead (y < 380)
        zone1 = ClinicalSeverityEngine.classify_anatomical_zone([400, 100, 600, 200], 1000, 1000)
        self.assertEqual(zone1, "forehead")
        
        # Chin (y > 720)
        zone2 = ClinicalSeverityEngine.classify_anatomical_zone([400, 750, 600, 850], 1000, 1000)
        self.assertEqual(zone2, "chin")
        
        # Nose (center middle)
        zone3 = ClinicalSeverityEngine.classify_anatomical_zone([450, 450, 550, 550], 1000, 1000)
        self.assertEqual(zone3, "nose")

    def test_clinical_severity_scoring(self):
        # Mock detections
        detections = [
            {"bbox": [100, 100, 150, 150], "confidence": 0.85},
            {"bbox": [120, 120, 160, 160], "confidence": 0.78},
            {"bbox": [500, 800, 550, 850], "confidence": 0.90}
        ]
        assessment = ClinicalSeverityEngine.evaluate(detections, 1000, 1000)
        self.assertEqual(assessment["total_lesions"], 3)
        self.assertEqual(assessment["severity_level"], "MILD")
        self.assertEqual(assessment["severity_code"], 1)

    def test_recommender(self):
        recs_mild = ClinicalRecommender.get_recommendations(1)
        self.assertIn("Topical Benzoyl Peroxide", str(recs_mild["primary_therapies"]))
        
        recs_severe = ClinicalRecommender.get_recommendations(3)
        self.assertIn("Oral Antibiotic", str(recs_severe["primary_therapies"]))

    def test_inference_on_synthetic_image(self):
        # Create a blank RGB test image
        test_img = np.zeros((320, 320, 3), dtype=np.uint8)
        res = self.detector.detect(test_img, conf=0.1)
        self.assertIn("detections", res)
        self.assertIn("clinical_assessment", res)

    def test_visualizer(self):
        test_img = np.zeros((320, 320, 3), dtype=np.uint8)
        detections = [{"bbox": [50, 50, 100, 100], "confidence": 0.88}]
        rendered = ClinicalVisualizer.draw_detections(test_img, detections)
        self.assertEqual(rendered.shape, (320, 320, 3))
        
        heatmap = ClinicalVisualizer.generate_heatmap(test_img, detections)
        self.assertEqual(heatmap.shape, (320, 320, 3))

if __name__ == "__main__":
    unittest.main()
