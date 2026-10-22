
from pathlib import Path
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "processed" / "meajor_clean.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed" / "meajor_ready.csv"
)

print("=== PREPARACION FINAL DE MEAJOR ===")

# Leer los datos
df = pd.read_csv(
    INPUT_FILE,
    usecols=[
        "subject",
        "body",
        "label",
        "source",
        "language"
    ]
)

print(f"Registros iniciales: {len(df)}")

# Eliminar registros sin cuerpo o etiqueta
df = df.dropna(subset=["body", "label"]).copy()

# Validar las etiquetas
df = df[df["label"].isin([0, 1])].copy()
df["label"] = df["label"].astype(int)

# Normalizar textos para detectar equivalencias
def normalize_text(text):
    if pd.isna(text):
        return ""

    text = str(text).casefold()
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["normalized_body"] = df["body"].map(
    normalize_text
)

# Eliminar cuerpos vacios
df = df[df["normalized_body"] != ""].copy()

# Identificar textos con etiquetas contradictorias
label_counts = (
    df.groupby("normalized_body")["label"]
    .nunique()
)

conflicting_texts = set(
    label_counts[label_counts > 1].index
)

print(
    "Grupos con etiquetas contradictorias:",
    len(conflicting_texts)
)

before = len(df)

# Eliminar todas las filas de grupos contradictorios
df = df[
    ~df["normalized_body"].isin(conflicting_texts)
].copy()

print(
    "Filas eliminadas por contradicciones:",
    before - len(df)
)

# Eliminar duplicados normalizados
before = len(df)

df = df.drop_duplicates(
    subset=["normalized_body"],
    keep="first"
).copy()

print(
    "Duplicados adicionales eliminados:",
    before - len(df)
)

# Conservar el texto original para entrenamiento
df["subject"] = df["subject"].fillna("")
df["source"] = df["source"].fillna("unknown")
df["language"] = df["language"].fillna("unknown")

df = df[
    [
        "subject",
        "body",
        "label",
        "source",
        "language"
    ]
].reset_index(drop=True)

# Validaciones finales
normalized = df["body"].map(normalize_text)

assert normalized.ne("").all()
assert not normalized.duplicated().any()
assert df["label"].isin([0, 1]).all()

# Guardar el nuevo archivo
df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)

print("\n=== RESULTADOS FINALES ===")

print(f"Registros finales: {len(df)}")

print("\nDistribucion por etiqueta:")
print(df["label"].value_counts().sort_index())

print("\nDistribucion por fuente:")
print(
    pd.crosstab(
        df["source"],
        df["label"]
    )
)

print("\nDuplicados normalizados restantes:")
print(normalized.duplicated().sum())

print("\nArchivo generado:")
print(OUTPUT_FILE)

print("\nPreparacion completada")
