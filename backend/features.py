from pathlib import Path

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "Social_media_impact_on_life.csv"
MODEL = BASE / "models" / "social_media_impact.joblib"
TARGET = "Overall_Impact"

OPTIONS = {
    "Gender": ["Female", "Male", "Non-Binary", "Prefer not to say"],
    "Academic_Level": ["High School", "Undergraduate", "Postgraduate"],
    "Primary_Platform": ["Instagram", "TikTok", "YouTube", "Snapchat", "LinkedIn", "Reddit", "X (Twitter)"],
    "Device_Type": ["Smartphone", "Tablet", "Laptop/PC"],
    "Social_Comparison_Frequency": ["Never", "Rarely", "Sometimes", "Frequently", "Always"],
}


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    Age: int = Field(ge=13, le=100)
    Gender: str
    Academic_Level: str
    Primary_Platform: str
    Daily_Usage_Hours: float = Field(ge=0, le=24)
    Weekend_Extra_Hours: float = Field(ge=0, le=24)
    Device_Type: str
    Sleep_Duration_Hours: float = Field(ge=0, le=24)
    Sleep_Quality_Score: int = Field(ge=1, le=5)
    Late_Night_Usage: bool
    Social_Comparison_Frequency: str
    Perceived_Stress_Score: float | None = Field(default=None, ge=0, le=40)
    Mental_Health_Index: int = Field(ge=0, le=100)
    Academic_Performance_GPA: float | None = Field(default=None, ge=0, le=4)


COLUMNS = list(Profile.model_fields)
CATEGORICAL = [*OPTIONS, "Late_Night_Usage"]
NUMERIC = [name for name in COLUMNS if name not in CATEGORICAL]


def feature_frame(data):
    frame = data.loc[:, COLUMNS].copy()
    frame[NUMERIC] = frame[NUMERIC].astype(float)
    return frame
