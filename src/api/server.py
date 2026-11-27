"""
FastAPI REST Service for Dermatrack AI.
Exposes endpoints for acne lesion detection, clinical severity scoring,
and batch clinical analysis.
"""

import io
from fastapi import FastAPI, File, UploadFile, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from PIL import Image
import numpy as np

from src.core.detector import AcneDetector
from src.core.visualizer import ClinicalVisualizer
from src.clinical.recommender import ClinicalRecommender

app = FastAPI(
    title="Dermatrack AI - Clinical Acne Detection & Severity API",
    description="REST API for automated acne lesion detection, GAGS severity grading, and evidence-based clinical recommendations.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = AcneDetector()

@app.get("/")
def root():
    return {
        "service": "Dermatrack AI Clinical Inference Engine",
        "status": "online",
        "version": "1.0.0",
        "contributors": [
            "Shrey Bimal Dave (23000298)",
            "Kathit Dhiren Parikh (23000209)",
            "Jaival Uday Patel (23000300)"
        ],
        "faculty_guide": "Dr. Jaideepsinh Raulji",
        "institution": "Navrachana University, Vadodara",
        "endpoints": ["/health", "/detect", "/diagnose", "/overlay"]
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "Dermatrack AI",
        "model_loaded": detector.model_path,
        "classes": ["Acne"]
    }

@app.post("/detect")
async def detect_acne(
    file: UploadFile = File(...),
    conf: float = Query(0.25, ge=0.05, le=0.95, description="Confidence threshold")
):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        results = detector.detect(image, conf=conf)
        return JSONResponse(content=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/diagnose")
async def full_diagnosis(
    file: UploadFile = File(...),
    conf: float = Query(0.25, ge=0.05, le=0.95)
):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        res = detector.detect(image, conf=conf)
        
        severity_code = res["clinical_assessment"]["severity_code"]
        recs = ClinicalRecommender.get_recommendations(severity_code)
        
        return JSONResponse(content={
            **res,
            "clinical_decision_support": recs
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/overlay")
async def get_overlay_image(
    file: UploadFile = File(...),
    conf: float = Query(0.25, ge=0.05, le=0.95),
    show_zones: bool = Query(False)
):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        res = detector.detect(image, conf=conf)
        
        rendered = ClinicalVisualizer.draw_detections(
            np.array(image),
            res["detections"],
            res["clinical_assessment"],
            show_zones=show_zones
        )
        
        pil_img = Image.fromarray(rendered)
        buf = io.BytesIO()
        pil_img.save(buf, format="JPEG", quality=92)
        buf.seek(0)
        
        return Response(content=buf.getvalue(), media_type="image/jpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.server:app", host="0.0.0.0", port=8000, reload=False)
