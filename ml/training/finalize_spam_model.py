
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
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

# Archivos de datos
TRAIN_FILE = DATA_DIR / "train.csv"
VAL_FILE = DATA_DIR / "validation.csv"
TEST_FILE = DATA_DIR / "test.csv"

print("=== EVALUACION FINAL HAM/SPAM ===")

# Cargar conjuntos
train = pd.read_csv(TRAIN_FILE)
validation = pd.read_csv(VAL_FILE)
test = pd.read_csv(TEST_FILE)

# Verificar integridad
for name, data in [
    ("train", train),
    ("validation", validation),
    ("test", test)
]:
    if not {"text", "label"}.issubset(data.columns):
        raise ValueError(f"Columnas incorrectas: {name}")

    if data[["text", "label"]].isna().any().any():
        raise ValueError(f"Datos vacios: {name}")

    if not data["label"].isin([0, 1]).all():
        raise ValueError(f"Etiquetas invalidas: {name}")

    if data["text"].duplicated().any():
        raise ValueError(f"Textos duplicados: {name}")

# Comprobar que no existen textos compartidos
sets = [
    set(data["text"].astype(str))
    for data in [train, validation, test]
]

if any(sets[i] & sets[j] for i, j in [(0, 1), (0, 2), (1, 2)]):
    raise ValueError("Hay textos compartidos entre conjuntos")

# Entrenamiento definitivo usando train + validation
training_data = pd.concat(
    [train, validation],
    ignore_index=True
)

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            max_features=10000,
            ngram_range=(1, 2)
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])

print(f"Correos para entrenamiento final: {len(training_data)}")

model.fit(
    training_data["text"].astype(str),
    training_data["label"]
)

# Evaluacion con test.csv
predictions = model.predict(test["text"].astype(str))

accuracy = accuracy_score(test["label"], predictions)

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

print("\n=== RESULTADOS FINALES ===")
print(f"Exactitud: {accuracy:.4f}")

print("\nReporte:")
print(
    classification_report(
        test["label"],
        predictions,
        labels=[0, 1],
        target_names=["HAM", "SPAM"],
        zero_division=0
    )
)

print("Matriz de confusion:")
print(matrix)

# Guardar modelo entrenado
MODEL_FILE = MODEL_DIR / "spam_classifier.joblib"
joblib.dump(model, MODEL_FILE)

# Guardar resultados
results = {
    "model": "TF-IDF + LogisticRegression",
    "classes": {"0": "HAM", "1": "SPAM"},
    "training_samples": len(training_data),
    "test_samples": len(test),
    "test_accuracy": accuracy,
    "classification_report": report,
    "confusion_matrix": matrix.tolist()
}

RESULTS_FILE = MODEL_DIR / "spam_metrics.json"

with RESULTS_FILE.open("w", encoding="utf-8") as file:
    json.dump(results, file, indent=2, ensure_ascii=False)

print("\nModelo guardado en:")
print(MODEL_FILE)

print("\nMetricas guardadas en:")
print(RESULTS_FILE)
