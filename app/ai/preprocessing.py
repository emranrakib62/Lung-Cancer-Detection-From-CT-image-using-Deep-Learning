import numpy as np
from PIL import Image

def preprocess_image(file_path: str, ai_model):
    image = Image.open(file_path).convert("RGB").resize((ai_model.input_width, ai_model.input_height))
    array = np.asarray(image, dtype=np.float32)
    mode = (ai_model.preprocessing or "embedded").lower()
    if mode == "scale_0_1": array /= 255.0
    elif mode == "embedded": pass
    elif mode == "inception_v3":
        from tensorflow.keras.applications.inception_v3 import preprocess_input; array = preprocess_input(array)
    elif mode == "mobilenet_v2":
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input; array = preprocess_input(array)
    elif mode == "resnet50":
        from tensorflow.keras.applications.resnet50 import preprocess_input; array = preprocess_input(array)
    elif mode == "densenet":
        from tensorflow.keras.applications.densenet import preprocess_input; array = preprocess_input(array)
    elif mode == "xception":
        from tensorflow.keras.applications.xception import preprocess_input; array = preprocess_input(array)
    elif mode == "efficientnet":
        from tensorflow.keras.applications.efficientnet import preprocess_input; array = preprocess_input(array)
    else: raise ValueError(f"Unsupported preprocessing mode: {mode}")
    return np.expand_dims(array, axis=0)
