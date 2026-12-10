from pathlib import Path
import json
import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI(
    title="Pakistan Used Car Price Prediction API",
    description="Lab 06 Multiple Linear Regression Model"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# File paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model" / "model.joblib"
METADATA_PATH = BASE_DIR / "model" / "metadata.json"

# Load model bundle
model = None
feature_columns = None
reference_year = 2020
load_error = None

try:
    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    feature_columns = bundle["feature_columns"]
    reference_year = bundle["reference_year"]
except Exception as e:
    load_error = str(e)


# Input validation
class CarInput(BaseModel):
    model: Literal[
        "Alto",
        "City IVTEC",
        "Civic",
        "Corolla GLI",
        "Cultus VXR",
        "Mehran VXR"
    ]

    year: int = Field(ge=2005, le=2018)
    km: float = Field(ge=1000, le=300000)
    fuel: Literal["Petrol", "CNG"]


@app.get("/")
def home():
    return {
        "message": "Used Car Price Prediction API is running",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "ok" if model is not None else "model_not_ready",
        "model_loaded": model is not None,
        "error": load_error
    }


@app.get("/options")
def options():
    return {
        "models": [
            "Alto",
            "City IVTEC",
            "Civic",
            "Corolla GLI",
            "Cultus VXR",
            "Mehran VXR"
        ],
        "fuels": ["Petrol", "CNG"],
        "year_min": 2005,
        "year_max": 2018,
        "km_min": 1000,
        "km_max": 300000
    }


@app.post("/predict")
def predict(car: CarInput):

    if model is None:
        raise HTTPException(
            status_code=503,
            detail=f"Model not loaded: {load_error}"
        )

    # Convert user input into model features
    row = pd.DataFrame([{
        "Age": reference_year - car.year,
        "KM_k": car.km / 1000,
        "CNG": int(car.fuel == "CNG"),
        "Model": car.model
    }])

    # One-hot encoding
    encoded = pd.get_dummies(
        row,
        columns=["Model"],
        dtype=int
    )

    # Match exact training feature columns
    encoded = encoded.reindex(
        columns=feature_columns,
        fill_value=0
    )

    prediction = float(model.predict(encoded)[0])

    return {
        "model": car.model,
        "year": car.year,
        "km": car.km,
        "fuel": car.fuel,
        "estimated_price_lakh": round(prediction, 2),
        "estimated_price_pkr": round(prediction * 100000),
        "currency": "PKR",
        "note": "Ye historical data par based estimated price hai."
    }