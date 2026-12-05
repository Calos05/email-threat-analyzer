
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
TEST_FILE = DATA_DIR / "phishing_test.csv"

print("=== ENTRENAMIENTO Y EVALUACION DEL MODELO DE PHISHING ===")

# 1. Verificar archivos
for path in [TRAIN_FILE, VAL_FILE, TEST_FILE]:
    if not path.exists():
        raise FileNotFoundError(f"No se encontro: {path}")

# 2. Cargar conjuntos de datos
columns = ["subject", "body", "label", "source"]

train = pd.read_csv(TRAIN_FILE, usecols=columns)
validation = pd.read_csv(VAL_FILE, usecols=columns)
test = pd.read_csv(TEST_FILE, usecols=columns)

# 3. Validar integridad de los datos
for name, df in [
    ("Entrenamiento", train),
    ("Validacion", validation),
    ("Prueba", test)
]:
    if df.empty:
        raise ValueError(f"El conjunto {name} esta vacio")

    if df["label"].isna().any():
        raise ValueError(f"Hay etiquetas vacias: {name}")

    if not df["label"].isin([0, 1]).all():
        raise ValueError(f"Etiquetas invalidas: {name}")

    subjects = df["subject"].fillna("").astype(str).str.strip()
    bodies = df["body"].fillna("").astype(str).str.strip()

    sin_contenido = subjects.eq("") & bodies.eq("")

    if sin_contenido.any():
        raise ValueError(
            f"Hay {sin_contenido.sum()} correos sin asunto ni cuerpo: {name}"
        )

    if df["source"].isna().any():
        raise ValueError(f"Hay fuentes sin identificar: {name}")

# 4. Preparar el texto de los correos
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

X_test = prepare_text(test)
y_test = test["label"].astype(int)

print(f"\nCorreos de entrenamiento: {len(train)}")
print(f"Correos de validacion: {len(validation)}")
print(f"Correos de prueba: {len(test)}")

# 5. Crear el modelo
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

# 6. Entrenar exclusivamente con el conjunto de entrenamiento
print("\n=== ENTRENAMIENTO ===")

model.fit(X_train, y_train)

print("Entrenamiento completado")

# 7. Evaluar con el conjunto de validacion
print("\n=== RESULTADOS DE VALIDACION ===")

val_predictions = model.predict(X_val)

print(f"Exactitud: {accuracy_score(y_val, val_predictions):.4f}")

print("\nReporte de clasificacion:")
print(
    classification_report(
        y_val,
        val_predictions,
        labels=[0, 1],
        target_names=["LEGITIMO", "PHISHING"],
        digits=4,
        zero_division=0
    )
)

print("\nMatriz de confusion:")
print(confusion_matrix(y_val, val_predictions, labels=[0, 1]))

# 8. Evaluacion final con el conjunto de prueba
# Este conjunto no se utiliza para entrenar ni ajustar el modelo.
print("\n=== EVALUACION FINAL: CONJUNTO DE PRUEBA ===")

test_predictions = model.predict(X_test)

print(f"Exactitud: {accuracy_score(y_test, test_predictions):.4f}")

print("\nReporte de clasificacion:")
print(
    classification_report(
        y_test,
        test_predictions,
        labels=[0, 1],
        target_names=["LEGITIMO", "PHISHING"],
        digits=4,
        zero_division=0
    )
)

print("\nMatriz de confusion:")
print(confusion_matrix(y_test, test_predictions, labels=[0, 1]))

# 9. Evaluar resultados por fuente
print("\n=== RESULTADOS POR FUENTE: CONJUNTO DE PRUEBA ===")

for source in sorted(test["source"].dropna().unique()):
    mask = test["source"] == source

    source_accuracy = accuracy_score(
        y_test[mask],
        test_predictions[mask.to_numpy()]
    )

    print(
        f"{source}: {source_accuracy:.4f} "
        f"({mask.sum()} correos)"
    )

print("\n=== PROCESO COMPLETADO ===")
print("El modelo fue entrenado con train.")
print("Validation se utilizo para evaluacion.")
print("Test se utilizo para la evaluacion final.")
print("El modelo todavia no se ha guardado.")

import joblib

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_FILE = MODEL_DIR / "phishing_model.joblib"

joblib.dump(model, MODEL_FILE)

print(f"\nModelo guardado correctamente en: {MODEL_FILE}")