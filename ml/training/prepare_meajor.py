
from pathlib import Path

import pandas as pd

# Rutas
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw"
    / "meajor_cleaned_preprocessed.parquet.gzip"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "meajor_clean.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=== PREPARACION DE MEAJOR ===")

# Leer columnas necesarias
df = pd.read_parquet(
    INPUT_FILE,
    columns=[
        "subject",
        "body",
        "label",
        "source",
        "language"
    ]
)

print(f"Registros originales: {len(df)}")

# Eliminar registros sin cuerpo o etiqueta
df = df.dropna(subset=["body", "label"]).copy()

# Preparar textos
df["body"] = df["body"].astype(str).str.strip()

df["subject"] = (
    df["subject"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Quitar cuerpos vacios
df = df[df["body"] != ""].copy()

# Comprobar etiquetas
df = df[df["label"].isin([0, 1])].copy()
df["label"] = df["label"].astype(int)

print(f"Registros validos: {len(df)}")

# Buscar cuerpos con etiquetas contradictorias
label_counts = df.groupby("body")["label"].nunique()

conflicting_texts = set(
    label_counts[label_counts > 1].index
)

print(
    "Textos con etiquetas contradictorias:",
    len(conflicting_texts)
)

# Eliminar todas las filas asociadas a conflictos
before_conflicts = len(df)

df = df[
    ~df["body"].isin(conflicting_texts)
].copy()

print(
    "Registros eliminados por conflictos:",
    before_conflicts - len(df)
)

# Eliminar cuerpos duplicados
before_duplicates = len(df)

df = df.drop_duplicates(
    subset=["body"],
    keep="first"
).copy()

print(
    "Duplicados eliminados:",
    before_duplicates - len(df)
)

# Preparar datos finales
df = df[
    ["subject", "body", "label", "source", "language"]
].copy()

df = df.reset_index(drop=True)

# Validaciones finales
assert not df["body"].duplicated().any()
assert not df["body"].isna().any()
assert df["label"].isin([0, 1]).all()

# Guardar una copia limpia
df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)

print("\n=== RESULTADOS FINALES ===")

print(f"Registros finales: {len(df)}")

print("\nDistribucion por categoria:")
print(df["label"].value_counts().sort_index())

print("\nDistribucion por fuente:")
print(df["source"].value_counts(dropna=False))

print("\nArchivo generado:")
print(OUTPUT_FILE)

print("\nPreparacion completada")
