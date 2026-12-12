from functools import lru_cache

import joblib
import pandas as pd

from .features import MODEL, Profile, feature_frame


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL)


def predict(profile: Profile):
    model = load_model()
    frame = feature_frame(pd.DataFrame([profile.model_dump()]))
    probabilities = model.predict_proba(frame)[0]
    scores = {str(label): float(score) for label, score in zip(model.classes_, probabilities)}
    return {"impact": max(scores, key=scores.get), "probabilities": scores}
