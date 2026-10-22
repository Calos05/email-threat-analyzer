
from pathlib import Path
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_FILE = (
    BASE_DIR / "data" / "processed" / "meajor_clean.csv"
)

print("=== REVISION DE SIMILITUD DE MEAJOR ===")

df = pd.read_csv(
    DATASET_FILE,
    usecols=["body", "subject", "label", "source"],
    dtype={"body": "string", "subject": "string"}
)

print(f"Registros analizados: {len(df)}")

# Normalizar sin modificar los textos originales
def normalize_text(text):
    if pd.isna(text):
        return ""

    text = str(text).casefold()
    text = re.sub(r"\s+", " ", text)

    return text.strip()

df["normalized_body"] = df["body"].map(
    normalize_text
)

# Comprobar duplicados despues de normalizar
duplicates = df["normalized_body"].duplicated().sum()

print("\n=== DUPLICADOS NORMALIZADOS ===")
print(f"Duplicados: {duplicates}")
print(
    "Textos normalizados unicos:",
    df["normalized_body"].nunique()
)

# Buscar textos normalizados con etiquetas diferentes
conflicts = (
    df.groupby("normalized_body")["label"]
    .nunique()
)

conflicting_texts = conflicts[conflicts > 1]

print("\n=== CONFLICTOS NORMALIZADOS ===")
print(
    "Textos con etiquetas contradictorias:",
    len(conflicting_texts)
)

# Revisar distribucion de fuentes y etiquetas
print("\n=== DISTRIBUCION POR FUENTE ===")

print(
    pd.crosstab(
        df["source"],
        df["label"]
    )
)

# Revisar asuntos vacios
print("\n=== ASUNTOS ===")

empty_subjects = (
    df["subject"].fillna("").str.strip() == ""
).sum()

print(f"Asuntos vacios: {empty_subjects}")

print("\nRevision completada")
print("No se modifico el dataset original")
