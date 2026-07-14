import numpy as np, pytest
from app.ai.model_loader import ModelConfigurationError, resolve_model_path
from app.ai.predictor import CLASS_NAMES, _softmax

def test_class_mapping(): assert CLASS_NAMES==["Benign","Malignant","Normal"]
def test_softmax_output():
    p=_softmax(np.array([1.,2.,3.]));assert p.shape==(3,) and abs(float(p.sum())-1)<1e-6
def test_missing_model_handling():
    with pytest.raises(ModelConfigurationError): resolve_model_path("missing.keras")
