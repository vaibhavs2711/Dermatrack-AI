"""
Dermatrack AI - Production Streamlit Diagnostic & Decision Support Portal.
Offers real-time acne lesion detection with facial landmark tracking,
GAGS clinical scoring, regional density heatmaps, and consultation report export.
"""

import os
import glob
import json
import numpy as np
from PIL import Image
import streamlit as st
import cv2

from src.core.detector import AcneDetector
from src.core.visualizer import ClinicalVisualizer
from src.clinical.recommender import ClinicalRecommender
from src.utils.report_gen import generate_clinical_text_report

# Page configuration
st.set_page_config(
    page_title="Dermatrack AI | Clinical Acne Diagnostic System",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #64748b;
        margin-bottom: 1.2rem;
    }
    .status-pill {
        background-color: #ecfdf5;
        color: #065f46;
        border: 1px solid #a7f3d0;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.8rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_detector():
    weights = os.path.join("models", "weights", "best.pt")
    if not os.path.exists(weights):
        weights = "yolov8n.pt"
    return AcneDetector(model_path=weights)

# Sidebar
st.sidebar.image("https://img.icons8.com/fluency/96/dermatology.png", width=64)
st.sidebar.title("Dermatrack AI")
st.sidebar.markdown("**Clinical Acne Lesion Detection & Severity Assessment Engine**")
st.sidebar.markdown("---")

st.sidebar.markdown("### 🎛️ Detection Sensitivity")
conf_thresh = st.sidebar.slider(
    "Confidence Threshold",
    min_value=0.10,
    max_value=0.90,
    value=0.35,  # Robust default avoiding false positives
    step=0.05,
    help="Higher values eliminate false detections; lower values capture subtle micro-lesions."
)

iou_thresh = st.sidebar.slider(
    "IoU Overlap Filter",
    min_value=0.20,
    max_value=0.70,
    value=0.45,
    step=0.05
)

st.sidebar.markdown("### 👁️ Clinical Display Controls")
show_zones = st.sidebar.checkbox("Track Facial Zones (Forehead/Cheeks/Chin)", value=True)
enable_heatmap = st.sidebar.checkbox("Render Lesion Density Heatmap", value=False)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Project Contributors:**\n"
    "- Shrey Bimal Dave (23000298)\n"
    "- Kathit Dhiren Parikh (23000209)\n"
    "- Jaival Uday Patel (23000300)\n\n"
    "**Faculty Guide:**\n"
    "- Dr. Jaideepsinh Raulji\n\n"
    "*Department of CSE, Navrachana University, Vadodara*"
)

# Main Header
st.markdown('<div class="main-header">🩺 Dermatrack AI: Clinical Diagnostic Portal</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Automated Facial Acne Localization, GAGS Severity Scoring, and Evidence-Based Decision Support</div>', unsafe_allow_html=True)
st.markdown('<span class="status-pill">● Intelligent Facial Tracking & Skin Filter Active</span>', unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3 = st.tabs(["🔍 Clinical Diagnosis", "📊 Model Performance & Benchmarks", "📖 Clinical Guidelines & Architecture"])

detector = load_detector()
detector.conf_thresh = conf_thresh
detector.iou_thresh = iou_thresh

with tab1:
    col_input, col_meta = st.columns([2, 1])
    
    with col_input:
        input_mode = st.radio("Choose Input Mode:", ["Upload Photo", "Live Webcam", "Sample Patient Gallery"], horizontal=True)
        target_image = None
        
        if input_mode == "Upload Photo":
            uploaded = st.file_uploader("Upload Facial Photograph (JPEG, PNG, WEBP):", type=["jpg", "jpeg", "png", "webp"])
            if uploaded:
                target_image = Image.open(uploaded)
                
        elif input_mode == "Live Webcam":
            st.info("💡 Look straight into the camera under balanced room lighting for best facial tracking.")
            cam_img = st.camera_input("Capture Patient Facial Photo:")
            if cam_img:
                target_image = Image.open(cam_img)
                
        elif input_mode == "Sample Patient Gallery":
            sample_dir = os.path.join("data", "quick_sample", "test", "images")
            if os.path.exists(sample_dir):
                sample_files = glob.glob(os.path.join(sample_dir, "*.*"))[:10]
                if sample_files:
                    selected_sample = st.selectbox("Select clinical test case:", sample_files, format_func=lambda x: os.path.basename(x))
                    target_image = Image.open(selected_sample)

    with col_meta:
        st.markdown("#### Patient Context")
        p_id = st.text_input("Patient ID / MRN:", value="PT-2026-0419")
        p_name = st.text_input("Patient Name:", value="Dermatology Patient")
        p_age = st.number_input("Patient Age:", min_value=10, max_value=85, value=21)

    if target_image is not None:
        st.markdown("---")
        
        # Run Detection
        with st.spinner("Analyzing dermatological imagery with facial tracking..."):
            res = detector.detect(target_image, conf=conf_thresh)
            assessment = res["clinical_assessment"]
            severity_code = assessment["severity_code"]
            treatment = ClinicalRecommender.get_recommendations(severity_code)
            
            # Prepare visualization
            if enable_heatmap:
                viz_img = ClinicalVisualizer.generate_heatmap(target_image, res["detections"])
            else:
                viz_img = ClinicalVisualizer.draw_detections(
                    target_image,
                    res["detections"],
                    assessment,
                    face_metadata=res.get("face_metadata"),
                    show_zones=show_zones
                )

        # Display Results in 2 Columns
        c1, c2 = st.columns([3, 2])
        
        with c1:
            st.markdown("#### Clinical Facial Mapping & Detections")
            st.image(viz_img, use_container_width=True)
            if res.get("face_detected"):
                st.caption("✅ Face successfully tracked. Background curtains, clothes, eyes, and mouth are actively filtered.")
            else:
                st.caption("ℹ️ Face landmark boundary not locked; fallback skin chromaticity filter applied.")
            
        with c2:
            st.markdown("#### Clinical Severity Assessment")
            
            m1, m2 = st.columns(2)
            with m1:
                st.metric("Total Lesions", assessment["total_lesions"])
                st.metric("Mean Confidence", f"{assessment['mean_confidence']*100:.1f}%")
            with m2:
                st.metric("GAGS Score", f"{assessment['gags_score']} / {assessment['gags_scale_max']}")
                st.metric("Severity Level", assessment["severity_level"])
                
            st.markdown(f"**Pathology Description:** {assessment['severity_description']}")
            
            st.markdown("##### Regional Lesion Distribution")
            reg = assessment["regional_distribution"]
            st.bar_chart(reg)
            
        # Clinical Decision Support Section
        st.markdown("---")
        st.markdown("### 📋 Evidence-Based Clinical Decision Support")
        
        r1, r2 = st.columns([1, 1])
        with r1:
            st.markdown(f"#### Therapeutic Protocol ({treatment['category']})")
            for t in treatment["primary_therapies"]:
                st.markdown(f"- 💊 **{t}**")
            st.info(f"**Escalation Guideline:** {treatment['clinical_escalation']}")
            
        with r2:
            st.markdown("#### Preventive & Patient Care Guidelines")
            for l in treatment["lifestyle_notes"]:
                st.markdown(f"- 🛡️ {l}")
                
            report_text = generate_clinical_text_report(p_id, p_name, res, treatment)
            st.download_button(
                label="📥 Download Clinical Consultation Report (.txt)",
                data=report_text,
                file_name=f"Dermatrack_Report_{p_id}.txt",
                mime="text/plain"
            )

with tab2:
    st.markdown("### Model Architecture & Performance Validation")
    summary_file = os.path.join("models", "metrics", "training_summary.json")
    if os.path.exists(summary_file):
        with open(summary_file, "r") as f:
            metrics = json.load(f)
            
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("mAP@0.50", f"{metrics.get('mAP50', 0):.3f}")
        k2.metric("mAP@0.50:0.95", f"{metrics.get('mAP50_95', 0):.3f}")
        k3.metric("Precision", f"{metrics.get('precision', 0):.3f}")
        k4.metric("Recall", f"{metrics.get('recall', 0):.3f}")
        st.json(metrics)
        
    st.markdown("#### Training Curves & Confusion Matrix")
    run_dir = os.path.join("models", "runs", "derma_quick")
    if os.path.exists(run_dir):
        metric_imgs = glob.glob(os.path.join(run_dir, "*.png"))
        if metric_imgs:
            cols = st.columns(2)
            for idx, img_p in enumerate(metric_imgs[:4]):
                with cols[idx % 2]:
                    st.image(img_p, caption=os.path.basename(img_p))

with tab3:
    st.markdown("### Clinical Frameworks & Technical Architecture")
    st.markdown("""
    #### 1. Global Acne Grading System (GAGS)
    The face is segmented into 5 anatomical regions relative to the tracked facial landmarks:
    - **Forehead**: Weight factor = 2 (Top 35% of facial height)
    - **Right Cheek**: Weight factor = 2 (Lateral cheekbone region)
    - **Left Cheek**: Weight factor = 2 (Lateral cheekbone region)
    - **Nose**: Weight factor = 1 (Central nasolabial unit)
    - **Chin**: Weight factor = 1 (Inferior mandibular region)
    
    #### 2. False-Positive Suppression Filters
    - **YuNet Face Tracker**: Confines analysis strictly to the patient's face, rejecting background curtains, furniture, and clothing.
    - **Facial Landmark Exclusion**: Automatic exclusion masks over eyes, eyebrows, and lips prevent misidentifying facial features as lesions.
    - **Skin Chromaticity Check**: YCrCb / HSV color verification ensures only cutaneous dermis is analyzed.
    """)
