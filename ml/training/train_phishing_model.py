
from pathlib import Path

import pandas as pd
import numpy as np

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

TRAIN_FILE = DATA_DIR / "phishing_train.csv"
VAL_FILE = DATA_DIR / "phishing_validation.csv"

print("=== ENTRENAMIENTO DEL MODELO DE PHISHING ===")

# Verificar archivos
for path in [TRAIN_FILE, VAL_FILE]:
    if not path.exists():
        raise FileNotFoundError(f"No se encontro: {path}")

# Cargar solo las columnas necesarias
columns = ["subject", "body", "label", "source"]

train = pd.read_csv(TRAIN_FILE, usecols=columns)
validation = pd.read_csv(VAL_FILE, usecols=columns)

# Comprobar la integridad de los datos
for name, df in [
    ("Entrenamiento", train),
    ("Validacion", validation)
]:
    if df[["body", "label"]].isna().any().any():
        raise ValueError(f"Datos obligatorios vacios: {name}")

    if not df["label"].isin([0, 1]).all():
        raise ValueError(f"Etiquetas invalidas: {name}")

# Preparar asunto y cuerpo
def prepare_text(df):
    subjects = df["subject"].fillna("").astype(str)
    bodies = df["body"].fillna("").astype(str)

    return (
        "Asunto: " + subjects +
        "\nContenido: " + bodies
    )

X_train = prepare_text(train)
y_train = train["label"].astype(int)

X_val = prepare_text(validation)
y_val = validation["label"].astype(int)

print(f"Correos de entrenamiento: {len(train)}")
print(f"Correos de validacion: {len(validation)}")

# Crear Pipeline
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

print("\nEntrenando modelo...")

model.fit(X_train, y_train)

print("Entrenamiento completado")

# Evaluar con el conjunto de validacion
predictions = model.predict(X_val)

accuracy = accuracy_score(y_val, predictions)

print("\n=== RESULTADOS DE VALIDACION ===")
print(f"Exactitud: {accuracy:.4f}")

print("\nReporte de clasificacion:")
print(
    classification_report(
        y_val,
        predictions,
        labels=[0, 1],
        target_names=["LEGITIMO", "PHISHING"],
        digits=4,
        zero_division=0
    )
)

print("\nMatriz de confusion:")
print(
    confusion_matrix(
        y_val,
        predictions,
        labels=[0, 1]
    )
)

print("\n=== RESULTADOS POR FUENTE ===")

for source in sorted(validation["source"].dropna().unique()):
    mask = validation["source"] == source

    source_accuracy = accuracy_score(
        y_val[mask],
        predictions[mask.to_numpy()]
    )

    print(
        f"{source}: {source_accuracy:.4f} "
        f"({mask.sum()} correos)"
    )

print("\nEvaluacion inicial completada")
print("El modelo todavia no se ha guardado")
print("El conjunto phishing_test.csv no se utilizo")
