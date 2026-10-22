
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"

TRAIN_FILE = DATA_DIR / "train.csv"
VALIDATION_FILE = DATA_DIR / "validation.csv"

print("=== ENTRENAMIENTO DEL MODELO HAM/SPAM ===")

# Comprobar archivos
for file in [TRAIN_FILE, VALIDATION_FILE]:
    if not file.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo: {file}"
        )

# Cargar datos
train = pd.read_csv(TRAIN_FILE)
validation = pd.read_csv(VALIDATION_FILE)

# Validar columnas y registros
for name, data in [
    ("Entrenamiento", train),
    ("Validacion", validation)
]:
    if not {"text", "label"}.issubset(data.columns):
        raise ValueError(f"Columnas incorrectas: {name}")

    if data[["text", "label"]].isna().any().any():
        raise ValueError(f"Valores vacios: {name}")

    if not data["label"].isin([0, 1]).all():
        raise ValueError(f"Etiquetas invalidas: {name}")

# Separar textos y etiquetas
X_train = train["text"].astype(str)
y_train = train["label"]

X_val = validation["text"].astype(str)
y_val = validation["label"]

# Comprobar que no existan textos compartidos
if set(X_train) & set(X_val):
    raise ValueError(
        "Existen correos compartidos entre entrenamiento y validacion"
    )

print(f"Correos de entrenamiento: {len(X_train)}")
print(f"Correos de validacion: {len(X_val)}")

# Crear modelo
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

# Entrenar
print("\nEntrenando modelo...")

model.fit(X_train, y_train)

print("Entrenamiento completado")

# Evaluar con validacion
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
        target_names=["HAM", "SPAM"],
        zero_division=0
    )
)

print("Matriz de confusion:")
print(
    confusion_matrix(
        y_val,
        predictions,
        labels=[0, 1]
    )
)

print("\nModelo entrenado y evaluado")
print("El modelo todavia no se ha guardado")
