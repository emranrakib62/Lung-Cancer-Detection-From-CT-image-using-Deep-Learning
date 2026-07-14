# Trained thesis models
Place the actual trained Keras model files here. The application never fabricates model weights or random predictions.

Expected filenames:
- `iv3mnv2.keras`
- `dnrn.keras`
- `resa.keras`
- `dda.keras`
- `enmnv3.keras`

The model class index order must match `CLASS_NAMES = ["Benign", "Malignant", "Normal"]` in `app/ai/predictor.py`.
If preprocessing is embedded inside the saved model, keep the database preprocessing value as `embedded`. Otherwise configure the correct external preprocessing mode.
