
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Rutas
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

TRAIN_FILE = DATA_DIR / "phishing_train.csv"
VAL_FILE = DATA_DIR / "phishing_validation.csv"
TEST_FILE = DATA_DIR / "phishing_test.csv"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("=== EVALUACION FINAL DEL MODELO DE PHISHING ===")

# Verificar los archivos
for file in [TRAIN_FILE, VAL_FILE, TEST_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"No se encontro: {file}")

# Cargar columnas necesarias
columns = ["subject", "body", "label", "source"]

train = pd.read_csv(TRAIN_FILE, usecols=columns)
validation = pd.read_csv(VAL_FILE, usecols=columns)
test = pd.read_csv(TEST_FILE, usecols=columns)

# Validar los datos
for name, data in [
    ("Entrenamiento", train),
    ("Validacion", validation),
    ("Prueba", test)
]:
    if data[["body", "label", "source"]].isna().any().any():
        raise ValueError(f"Datos obligatorios vacios: {name}")

    if not data["label"].isin([0, 1]).all():
        raise ValueError(f"Etiquetas invalidas: {name}")

# Preparar el texto de entrada
def prepare_text(data):
    subjects = data["subject"].fillna("").astype(str)
    bodies = data["body"].astype(str)

    return "Asunto: " + subjects + "\nContenido: " + bodies

# Verificar que los cuerpos normalizados no se repitan
def normalized_bodies(data):
    return set(
        data["body"]
        .astype(str)
        .str.casefold()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

train_bodies = normalized_bodies(train)
val_bodies = normalized_bodies(validation)
test_bodies = normalized_bodies(test)

if (
    train_bodies & val_bodies
    or train_bodies & test_bodies
    or val_bodies & test_bodies
):
    raise ValueError("Se detectaron textos compartidos")

# Combinar entrenamiento y validacion
training_data = pd.concat(
    [train, validation],
    ignore_index=True
)

X_train = prepare_text(training_data)
y_train = training_data["label"].astype(int)

X_test = prepare_text(test)
y_test = test["label"].astype(int)

print(f"Correos para entrenamiento final: {len(X_train)}")
print(f"Correos reservados para prueba: {len(X_test)}")

# Crear el mismo modelo utilizado en validacion
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            max_features=30000,
            min_df=2,
            ngram_range=(1, 2),
            sublinear_tf=True,
            dtype=np.float32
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

# Entrenar modelo final
print("\nEntrenando modelo final...")
model.fit(X_train, y_train)

print("Entrenamiento completado")

# Evaluacion final
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

report_text = classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["LEGITIMO", "PHISHING"],
    digits=4,
    zero_division=0
)

report_dict = classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["LEGITIMO", "PHISHING"],
    output_dict=True,
    zero_division=0
)

matrix = confusion_matrix(
    y_test,
    predictions,
    labels=[0, 1]
)

print("\n=== RESULTADOS FINALES ===")
print(f"Exactitud: {accuracy:.4f}")

print("\nReporte de clasificacion:")
print(report_text)

print("\nMatriz de confusion:")
print(matrix)

# Evaluacion por fuente
print("\n=== RESULTADOS POR FUENTE ===")

source_results = {}

for source in sorted(test["source"].unique()):
    mask = (test["source"] == source).to_numpy()

    source_accuracy = accuracy_score(
        y_test[mask],
        predictions[mask]
    )

    source_results[str(source)] = {
        "samples": int(mask.sum()),
        "accuracy": float(source_accuracy)
    }

    print(
        f"{source}: {source_accuracy:.4f} "
        f"({mask.sum()} correos)"
    )

# Guardar el modelo
MODEL_FILE = MODEL_DIR / "phishing_classifier.joblib"

joblib.dump(model, MODEL_FILE)

# Guardar las metricas
RESULTS_FILE = MODEL_DIR / "phishing_metrics.json"

results = {
    "model": "TF-IDF + LogisticRegression",
    "labels": {
        "0": "LEGITIMO",
        "1": "PHISHING"
    },
    "training_samples": len(X_train),
    "test_samples": len(X_test),
    "test_accuracy": float(accuracy),
    "classification_report": report_dict,
    "confusion_matrix": matrix.tolist(),
    "source_results": source_results
}

with RESULTS_FILE.open("w", encoding="utf-8") as file:
    json.dump(
        results,
        file,
        indent=2,
        ensure_ascii=False
    )

print("\n=== ARCHIVOS GENERADOS ===")
print(MODEL_FILE)
print(RESULTS_FILE)

print("\nEvaluacion final completada")
