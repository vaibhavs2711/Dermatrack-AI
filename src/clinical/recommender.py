"""
Clinical Decision Support & Care Recommendation Engine for DermaScan AI.
Provides evidence-based dermatological guidance according to global guidelines.
"""

from typing import Dict, Any, List

class ClinicalRecommender:
    """
    Supplies structured clinical guidance based on classified acne severity.
    """
    
    RECOMMENDATION_MATRIX = {
        0: {
            "category": "Maintenance & Prevention",
            "primary_therapies": [
                "Gentle non-stripping cleanser (twice daily)",
                "Non-comedogenic, oil-free broad-spectrum SPF 50 sunscreen",
                "Lightweight barrier-repairing moisturizer (ceramides, niacinamide)"
            ],
            "lifestyle_notes": [
                "Avoid aggressive scrubbing or physical abrasive exfoliants",
                "Maintain hydration and minimize touching the face"
            ],
            "clinical_escalation": "Routine skincare check-up; no prescription intervention indicated."
        },
        1: {
            "category": "First-Line Topical Therapy (Mild)",
            "primary_therapies": [
                "Topical Benzoyl Peroxide (2.5% - 5%) wash or leave-on gel",
                "Topical Salicylic Acid (2%) beta-hydroxy acid exfoliation",
                "Consider OTC Adapalene 0.1% retinoid gel at night"
            ],
            "lifestyle_notes": [
                "Introduce retinoids gradually (alternate nights) to avoid irritation",
                "Always apply broad-spectrum sunscreen due to increased photosensitivity"
            ],
            "clinical_escalation": "Re-evaluate after 6 to 8 weeks. Escalate if inflammatory lesions multiply."
        },
        2: {
            "category": "Combined Topical & Antimicrobial Protocol (Moderate)",
            "primary_therapies": [
                "Prescription Fixed-dose combination: Adapalene 0.1% / 0.3% + Benzoyl Peroxide 2.5%",
                "Topical Clindamycin 1% combined with Benzoyl Peroxide (to prevent antibiotic resistance)",
                "Topical Azelaic Acid (15% - 20%) for erythema and post-inflammatory hyperpigmentation (PIH)"
            ],
            "lifestyle_notes": [
                "Do not pick, squeeze, or manually express lesions to prevent hyperpigmentation and scarring",
                "Use non-greasy, water-based cosmetic and sunscreen products"
            ],
            "clinical_escalation": "Consult a certified dermatologist for supervised prescription management."
        },
        3: {
            "category": "Intensive Dual Prescription & Systemic Therapy (Severe)",
            "primary_therapies": [
                "Oral Antibiotic course (e.g., Doxycycline or Minocycline) paired with topical retinoid + BPO",
                "High-potency topical retinoid (Tazarotene 0.05% or Tretinoin 0.05% - 0.1%)",
                "Oral spironolactone evaluation for adult female hormonal acne presentations"
            ],
            "lifestyle_notes": [
                "Strict sun avoidance protocol when on oral tetracyclines",
                "Monitor for gastrointestinal or photosensitivity symptoms"
            ],
            "clinical_escalation": "Urgent dermatological assessment required. Monitor closely for deep scarring."
        },
        4: {
            "category": "Specialized Retinoid / Systemic Intervention (Very Severe / Cystic)",
            "primary_therapies": [
                "Systemic Oral Isotretinoin under certified dermatologist protocol",
                "Intralesional corticosteroid (triamcinolone) injection for acute painful cysts",
                "Comprehensive baseline and monthly liver function (LFT) and lipid profile testing"
            ],
            "lifestyle_notes": [
                "Strict teratogenic precautions and pregnancy prevention protocols",
                "Intensive lip and skin barrier hydration (petrolatum-based balms)"
            ],
            "clinical_escalation": "Immediate tertiary dermatological referral. Do not delay intervention."
        }
    }

    @classmethod
    def get_recommendations(cls, severity_code: int) -> Dict[str, Any]:
        """
        Retrieves recommended clinical pathway for a given severity code.
        """
        code = min(max(severity_code, 0), 4)
        return cls.RECOMMENDATION_MATRIX[code]
