
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

TRAIN_FILE = DATA_DIR / "train.csv"
VAL_FILE = DATA_DIR / "validation.csv"
TEST_FILE = DATA_DIR / "test.csv"

MODEL_FILE = MODEL_DIR / "spam_classifier.joblib"
RESULTS_FILE = MODEL_DIR / "spam_metrics.json"


def load_dataset(path, name):
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")

    data = pd.read_csv(path)

    if not {"text", "label"}.issubset(data.columns):
        raise ValueError(
            f"El archivo {name} debe contener las columnas text y label"
        )

    data = data[["text", "label"]].copy()

    data["text"] = data["text"].fillna("").astype(str).str.strip()
    data["label"] = pd.to_numeric(data["label"], errors="coerce")

    if data["label"].isna().any():
        raise ValueError(f"Hay etiquetas vacías o inválidas en {name}")

    if not data["label"].isin([0, 1]).all():
        raise ValueError(
            f"Las etiquetas de {name} deben ser 0 (HAM) o 1 (SPAM)"
        )

    data = data[data["text"] != ""]

    if data.empty:
        raise ValueError(f"El conjunto {name} no contiene textos válidos")

    return data


print("=== ENTRENAMIENTO DEL MODELO HAM/SPAM ===")

train = load_dataset(TRAIN_FILE, "train")
validation = load_dataset(VAL_FILE, "validation")
test = load_dataset(TEST_FILE, "test")

for name, data in [
    ("train", train),
    ("validation", validation),
    ("test", test)
]:
    if data["label"].nunique() != 2:
        raise ValueError(
            f"El conjunto {name} debe contener las dos clases: 0 y 1"
        )

    print(f"\n{name.upper()}: {len(data)} correos")
    print(data["label"].value_counts().sort_index())

# Comprobar que no existan textos repetidos entre conjuntos.
train_texts = set(train["text"])
validation_texts = set(validation["text"])
test_texts = set(test["text"])

if train_texts & validation_texts:
    raise ValueError("Hay textos repetidos entre train y validation")

if train_texts & test_texts:
    raise ValueError("Hay textos repetidos entre train y test")

if validation_texts & test_texts:
    raise ValueError("Hay textos repetidos entre validation y test")

# Entrenamiento final con train y validation.
training_data = pd.concat(
    [train, validation],
    ignore_index=True
)

# TF-IDF combinado: palabras y secuencias de caracteres.
# Esto permite detectar patrones lingüísticos y variaciones
# en direcciones, enlaces y escritura de los mensajes.
model = Pipeline([
    (
        "features",
        FeatureUnion([
            (
                "word_tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    strip_accents="unicode",
                    max_features=20000,
                    ngram_range=(1, 2),
                    sublinear_tf=True
                )
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char",
                    lowercase=True,
                    strip_accents="unicode",
                    max_features=20000,
                    ngram_range=(3, 5),
                    sublinear_tf=True
                )
            )
        ])
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42
        )
    )
])

print("\nEntrenando modelo...")
print(f"Correos utilizados: {len(training_data)}")

model.fit(
    training_data["text"],
    training_data["label"].astype(int)
)

print("Entrenamiento completado.")

# Evaluación con datos que el modelo no utilizó para entrenar.
predictions = model.predict(test["text"])

probabilities = model.predict_proba(test["text"])

accuracy = accuracy_score(
    test["label"],
    predictions
)

report = classification_report(
    test["label"],
    predictions,
    labels=[0, 1],
    target_names=["HAM", "SPAM"],
    output_dict=True,
    zero_division=0
)

matrix = confusion_matrix(
    test["label"],
    predictions,
    labels=[0, 1]
)

print("\n=== RESULTADOS DE PRUEBA ===")
print(f"Exactitud: {accuracy:.4f}")

print("\nReporte de clasificación:")
print(
    classification_report(
        test["label"],
        predictions,
        labels=[0, 1],
        target_names=["HAM", "SPAM"],
        zero_division=0
    )
)

print("Matriz de confusión:")
print(matrix)

# Guardar modelo.
joblib.dump(model, MODEL_FILE)

# Guardar métricas.
results = {
    "model": "TF-IDF palabras y caracteres + LogisticRegression",
    "classes": {
        "0": "HAM",
        "1": "SPAM"
    },
    "training_samples": len(training_data),
    "test_samples": len(test),
    "test_accuracy": float(accuracy),
    "classification_report": report,
    "confusion_matrix": matrix.tolist(),
    "average_spam_probability": float(
        probabilities[:, 1].mean()
    )
}

with RESULTS_FILE.open("w", encoding="utf-8") as file:
    json.dump(
        results,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nModelo guardado en:")
print(MODEL_FILE)

print("\nMétricas guardadas en:")
print(RESULTS_FILE)

print("\nProceso finalizado.")
