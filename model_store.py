# model_store.py
import joblib
from pathlib import Path

MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

def save_model(name: str, obj):
    joblib.dump(obj, MODEL_DIR / f"{name}.joblib")

def load_model(name: str):
    path = MODEL_DIR / f"{name}.joblib"
    if path.exists():
        return joblib.load(path)
    return None