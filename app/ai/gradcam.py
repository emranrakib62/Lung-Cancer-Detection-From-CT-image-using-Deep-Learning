class GradCAMUnavailable(RuntimeError): pass

def generate_gradcam(*args, **kwargs):
    raise GradCAMUnavailable("Explainability visualization is not configured for this model.")
