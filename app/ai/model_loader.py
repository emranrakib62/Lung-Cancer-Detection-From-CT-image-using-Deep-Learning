from pathlib import Path
from threading import Lock
from app.config import settings

_model_cache: dict[int, object] = {}
_lock = Lock()
CUSTOM_OBJECTS: dict[str, object] = {}

class ModelConfigurationError(RuntimeError):
    pass

def resolve_model_path(model_file: str | None) -> Path:
    if not model_file:
        raise ModelConfigurationError("AI model file is not configured. Please contact the system administrator.")
    root = Path(settings.model_directory).resolve()
    path = (root / model_file).resolve()
    if root not in path.parents or path.suffix.lower() not in {".keras", ".h5"}:
        raise ModelConfigurationError("Invalid model file path or format")
    if not path.exists():
        raise ModelConfigurationError("AI model file is not configured. Please contact the system administrator.")
    return path

def load_model(ai_model):
    with _lock:
        if ai_model.id in _model_cache:
            return _model_cache[ai_model.id]
        path = resolve_model_path(ai_model.model_file)
        try:
            import tensorflow as tf
            model = tf.keras.models.load_model(path, custom_objects=CUSTOM_OBJECTS, compile=False)
        except Exception as exc:
            raise ModelConfigurationError(f"AI model could not be loaded: {exc}") from exc
        _model_cache[ai_model.id] = model
        return model

def clear_model_cache(model_id: int | None = None):
    with _lock:
        _model_cache.clear() if model_id is None else _model_cache.pop(model_id, None)
