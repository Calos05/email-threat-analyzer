
from functools import lru_cache
from pathlib import Path

import joblib

# Carpeta principal del proyecto
PROJECT_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_DIR / "ml" / "models"


@lru_cache(maxsize=1)
def load_models():
    """Carga los modelos entrenados una sola vez."""

    phishing_path = MODEL_DIR / "phishing_classifier.joblib"
    spam_path = MODEL_DIR / "spam_classifier.joblib"

    if not phishing_path.is_file():
        raise FileNotFoundError("Falta el modelo de phishing")

    if not spam_path.is_file():
        raise FileNotFoundError("Falta el modelo de spam")

    phishing_model = joblib.load(phishing_path)
    spam_model = joblib.load(spam_path)

    return phishing_model, spam_model


def classify_email(subject: str, body: str):
    """Clasifica un correo mediante ambos modelos."""

    phishing_model, spam_model = load_models()

    # Mantener el formato utilizado en entrenamiento
    phishing_text = f"Asunto: {subject}\nContenido: {body}"

    # El modelo HAM/SPAM fue entrenado con texto simple
    spam_text = body

    phishing_prediction = int(
        phishing_model.predict([phishing_text])[0]
    )

    spam_prediction = int(
        spam_model.predict([spam_text])[0]
    )

    return {
        "phishing": {
            "prediction": phishing_prediction,
            "label": (
                "PHISHING"
                if phishing_prediction == 1
                else "LEGITIMO"
            )
        },
        "spam": {
            "prediction": spam_prediction,
            "label": (
                "SPAM"
                if spam_prediction == 1
                else "HAM"
            )
        }
    }
