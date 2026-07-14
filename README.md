# LungAI CT Classification System

A complete FastAPI/MySQL/TensorFlow web application for the thesis **“Comparative Evaluation of Deep Learning Models for Lung Cancer Classification Using CT Images.”** The system supports researcher/admin roles, patient and anonymous research records, case management, protected CT image upload, real Keras model inference, prediction history, class probabilities, review workflow, model comparison, PDF reports, model registry, CSV export, and audit logging.

> This AI prediction is intended for research and computer-aided decision support only. It does not replace diagnosis by a qualified radiologist or medical specialist.

## Stack
Python 3.11+, FastAPI, SQLAlchemy, MySQL 8+, TensorFlow/Keras, Jinja2, Bootstrap 5, Chart.js, ReportLab.

## Setup
1. Install Python 3.11+ and MySQL 8+.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and configure MySQL plus a strong `SECRET_KEY`.
5. Run `database/schema.sql` in MySQL, or create `lung_ai_db` manually.
6. Run `python init_db.py`.
7. Place the real trained model in `ml_models/`. Default expected file: `iv3mnv2.keras`.
8. Confirm the class order in `app/ai/predictor.py` exactly matches training: Benign, Malignant, Normal.
9. Confirm the model preprocessing configuration in the `ai_models` table. Seeded models use `embedded`; change this when the saved model expects external preprocessing.
10. Run `python run.py` and open `http://127.0.0.1:8000`.

## Default admin
- Email: `admin@lungai.com`
- Password: `Admin@123`

Change the administrator password after first sign-in.

## Real AI inference rule
Predictions only come from an actually loaded `.keras` or `.h5` model. Missing files produce the configuration error: **“AI model file is not configured. Please contact the system administrator.”** No random predictions or hard-coded confidence scores are used.

## CT image formats
Exported JPG, JPEG, PNG, and BMP images are supported. Raw DICOM is not claimed as supported. Files are validated by extension, MIME type, actual image content, size, and dimensions. Stored filenames use UUIDs. Images are served through an authenticated route.

## Model comparison data
The database seed includes thesis metrics for 5 baseline models, 5 pretrained models, and 5 hybrid models. IV3MNV2 is the default model metadata: validation accuracy 93.33%, test accuracy 93.33%, weighted F1 0.93. Stored research metrics are never used as per-image confidence.

## Testing
Run `pytest`.

## Production notes
Use HTTPS, `APP_ENV=production`, `DEBUG=false`, a strong secret key, a dedicated least-privilege MySQL user, reverse proxy, encrypted storage, backups, institutional privacy/ethics review, and clinically appropriate external model validation before handling real patient data.
