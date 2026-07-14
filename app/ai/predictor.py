import time
import numpy as np
from app.ai.model_loader import load_model
from app.ai.preprocessing import preprocess_image

CLASS_NAMES = ["Benign", "Malignant", "Normal"]

class InvalidModelOutput(RuntimeError):
    pass

def _softmax(v: np.ndarray) -> np.ndarray:
    z = v - np.max(v); e = np.exp(z); return e / e.sum()

def predict(file_path: str, ai_model) -> dict:
    model = load_model(ai_model)
    tensor = preprocess_image(file_path, ai_model)
    start = time.perf_counter()
    raw = model.predict(tensor, verbose=0)
    elapsed = (time.perf_counter() - start) * 1000
    values = np.asarray(raw)
    if values.ndim == 2 and values.shape[0] == 1: values = values[0]
    if values.shape != (3,): raise InvalidModelOutput(f"Expected model output shape (3,), received {values.shape}")
    probs = _softmax(values) if ai_model.output_is_logits else values.astype(float)
    if np.any(probs < 0) or probs.sum() <= 0: raise InvalidModelOutput("Invalid model probability output")
    probs = probs / probs.sum()
    idx = int(np.argmax(probs))
    return {"predicted_class": CLASS_NAMES[idx], "confidence_score": float(probs[idx]), "benign_probability": float(probs[0]), "malignant_probability": float(probs[1]), "normal_probability": float(probs[2]), "inference_time_ms": elapsed}
