"""
Patient Clinical Report Generator.
Generates structured text and markdown clinical summaries for export.
"""

from typing import Dict, Any
from datetime import datetime

def generate_clinical_text_report(
    patient_id: str,
    patient_name: str,
    results: Dict[str, Any],
    treatment_recs: Dict[str, Any]
) -> str:
    """
    Generates a formal dermatological consultation report.
    """
    assess = results.get("clinical_assessment", {})
    regions = assess.get("regional_distribution", {})
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""================================================================================
          DERMATRACK AI - CLINICAL DERMATOLOGICAL ASSESSMENT REPORT
================================================================================
Report Generated: {timestamp}
Patient ID:       {patient_id}
Patient Name:     {patient_name}
System Version:   Dermatrack AI v1.0.0 (YOLOv8 + GAGS Engine)
Institution:      Navrachana University, Vadodara
================================================================================

1. OBJECTIVE DETECTION SUMMARY
--------------------------------------------------------------------------------
Total Acne Lesions Counted:       {assess.get('total_lesions', 0)}
Mean Detection Confidence:         {assess.get('mean_confidence', 0.0) * 100:.1f}%
Confidence Threshold Applied:      {results.get('confidence_threshold', 0.25)}

2. CLINICAL SEVERITY & GRADING
--------------------------------------------------------------------------------
Global Acne Grading System (GAGS): {assess.get('gags_score', 0)} / {assess.get('gags_scale_max', 24)}
Clinical Severity Classification:  {assess.get('severity_level', 'N/A')} (Grade {assess.get('severity_code', 0)})
Clinical Pathological Description: {assess.get('severity_description', 'N/A')}

3. REGIONAL ANATOMICAL DISTRIBUTION
--------------------------------------------------------------------------------
  - Forehead Region:               {regions.get('forehead', 0)} lesions
  - Left Cheek Region:             {regions.get('left_cheek', 0)} lesions
  - Right Cheek Region:            {regions.get('right_cheek', 0)} lesions
  - Nasal / Central Midface:       {regions.get('nose', 0)} lesions
  - Chin / Mandibular Region:      {regions.get('chin', 0)} lesions

4. EVIDENCE-BASED CLINICAL DECISION SUPPORT
--------------------------------------------------------------------------------
Recommended Protocol Tier:         {treatment_recs.get('category', 'N/A')}

Primary Therapeutic Agents:
"""
    for therapy in treatment_recs.get("primary_therapies", []):
        report += f"  * {therapy}\n"
        
    report += "\nPatient Lifestyle & Preventive Guidelines:\n"
    for note in treatment_recs.get("lifestyle_notes", []):
        report += f"  - {note}\n"
        
    report += f"""
Escalation & Monitoring Pathway:
  > {treatment_recs.get('clinical_escalation', 'N/A')}

================================================================================
DISCLAIMER: Dermatrack AI is an assistive decision-support diagnostic system. 
This report does not replace independent clinical judgment by a licensed medical 
dermatologist.
================================================================================
"""
    return report
