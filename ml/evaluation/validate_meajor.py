
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "meajor_cleaned_preprocessed.parquet.gzip"
)

print("=== VALIDACION DEL DATASET MEAJOR ===")

# Leer solamente las columnas necesarias
df = pd.read_parquet(
    DATASET_FILE,
    columns=[
        "body",
        "subject",
        "label",
        "source",
        "language"
    ]
)

print(f"Registros originales: {len(df)}")

# Eliminar filas sin cuerpo o etiqueta
df = df.dropna(subset=["body", "label"]).copy()

# Normalizar espacios de los textos
df["body"] = df["body"].astype(str).str.strip()

# Eliminar cuerpos vacios
df = df[df["body"] != ""].copy()

# Validar etiquetas
invalid = ~df["label"].isin([0, 1])

print(f"Etiquetas invalidas: {invalid.sum()}")

df = df[~invalid].copy()

df["label"] = df["label"].astype(int)

print(f"Registros validos: {len(df)}")

# Buscar textos con etiquetas contradictorias
label_counts = df.groupby("body")["label"].nunique()

conflicting_bodies = label_counts[
    label_counts > 1
].index

print(
    "Textos con etiquetas contradictorias:",
    len(conflicting_bodies)
)

print("\n=== DISTRIBUCION POR ETIQUETA ===")
print(df["label"].value_counts().sort_index())

print("\n=== PRINCIPALES FUENTES ===")
print(df["source"].value_counts().head(10))

print("\n=== PRINCIPALES IDIOMAS ===")
print(df["language"].value_counts().head(10))

# Calcular duplicados exactos
duplicates = df["body"].duplicated().sum()

print("\n=== DUPLICADOS ===")
print(f"Textos duplicados: {duplicates}")
print(f"Textos unicos: {df['body'].nunique()}")

# Comprobar textos vacios despues de normalizar
print(f"Textos vacios: {(df['body'] == '').sum()}")

print("\nValidacion terminada")
print("No se modifico el archivo original")
