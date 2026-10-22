
from pathlib import Path
import re

import pandas as pd
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

INPUT_FILE = DATA_DIR / "meajor_ready.csv"

print("=== DIVISION DEL DATASET MEAJOR ===")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"No se encontro: {INPUT_FILE}"
    )

# Cargar el dataset limpio
df = pd.read_csv(INPUT_FILE)

required = {"subject", "body", "label", "source", "language"}

if not required.issubset(df.columns):
    raise ValueError("Faltan columnas necesarias")

if df[["body", "label", "source"]].isna().any().any():
    raise ValueError("Existen datos obligatorios vacios")

if not df["label"].isin([0, 1]).all():
    raise ValueError("Se encontraron etiquetas invalidas")

df["subject"] = df["subject"].fillna("")
df["language"] = df["language"].fillna("unknown")

# Comprobar duplicados normalizados
def normalize_text(text):
    text = str(text).casefold()
    return re.sub(r"\s+", " ", text).strip()

normalized = df["body"].map(normalize_text)

if normalized.eq("").any():
    raise ValueError("Existen cuerpos vacios")

if normalized.duplicated().any():
    raise ValueError("Existen duplicados normalizados")

print(f"Registros disponibles: {len(df)}")

# Estratificar por fuente y etiqueta
strata = (
    df["source"].astype(str)
    + "_"
    + df["label"].astype(str)
)

if strata.value_counts().min() < 7:
    raise ValueError(
        "Hay grupos demasiado pequenos para esta division"
    )

# 70% entrenamiento, 30% temporal
train, temp = train_test_split(
    df,
    test_size=0.30,
    random_state=42,
    stratify=strata
)

# 15% validacion y 15% prueba
temp_strata = (
    temp["source"].astype(str)
    + "_"
    + temp["label"].astype(str)
)

validation, test = train_test_split(
    temp,
    test_size=0.50,
    random_state=42,
    stratify=temp_strata
)

# Comprobar ausencia de textos compartidos
def normalized_set(data):
    return set(data["body"].map(normalize_text))

train_set = normalized_set(train)
val_set = normalized_set(validation)
test_set = normalized_set(test)

assert train_set.isdisjoint(val_set)
assert train_set.isdisjoint(test_set)
assert val_set.isdisjoint(test_set)

assert len(train) + len(validation) + len(test) == len(df)

# Guardar los conjuntos
sets = {
    "phishing_train.csv": train,
    "phishing_validation.csv": validation,
    "phishing_test.csv": test
}

for filename, data in sets.items():
    output = DATA_DIR / filename

    data.to_csv(
        output,
        index=False,
        encoding="utf-8"
    )

    print(f"\n=== {filename} ===")
    print(f"Registros: {len(data)}")

    print("\nDistribucion por etiqueta:")
    print(data["label"].value_counts().sort_index())

    print("\nDistribucion por fuente:")
    print(pd.crosstab(data["source"], data["label"]))

print("\nDIVISION COMPLETADA")
print("No existen duplicados normalizados entre conjuntos")
print("El conjunto de prueba queda reservado")
