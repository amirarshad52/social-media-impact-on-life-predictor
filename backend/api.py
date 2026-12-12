from fastapi import FastAPI, HTTPException

from .features import OPTIONS, Profile
from .predict import load_model, predict

app = FastAPI(title="Social Media Impact Predictor", version="1.0.0")


@app.get("/api/health")
def health():
    try:
        load_model()
    except FileNotFoundError as error:
        raise HTTPException(503, "Run python -m backend.train to train the model.") from error
    return {"status": "ok"}


@app.get("/api/options")
def options():
    return OPTIONS


@app.post("/api/predict")
def predict_impact(profile: Profile):
    for field, allowed in OPTIONS.items():
        if getattr(profile, field) not in allowed:
            raise HTTPException(422, f"Choose a supported value for {field}.")
    try:
        return predict(profile)
    except FileNotFoundError as error:
        raise HTTPException(503, "Run python -m backend.train to train the model.") from error
