
from pathlib import Path
from collections import Counter

import pandas as pd
import pyarrow.parquet as pq

# Rutas
BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_FILE = (
    BASE_DIR / "data" / "raw"
    / "meajor_cleaned_preprocessed.parquet.gzip"
)

print("=== INSPECCION DEL DATASET MEAJOR ===")

if not DATASET_FILE.exists():
    raise FileNotFoundError(
        f"No se encontro el archivo: {DATASET_FILE}"
    )

# Leer metadatos
parquet_file = pq.ParquetFile(DATASET_FILE)

print("\n=== INFORMACION GENERAL ===")
print(f"Registros: {parquet_file.metadata.num_rows}")
print(f"Columnas: {parquet_file.schema.names}")
print(f"Grupos de filas: {parquet_file.num_row_groups}")

# Leer dataset
df = pd.read_parquet(DATASET_FILE)

print("\n=== TIPOS DE DATOS ===")
print(df.dtypes.to_string())

print("\n=== VALORES VACIOS POR COLUMNA ===")
print(df.isna().sum().to_string())

print("\n=== DISTRIBUCION DE ETIQUETAS ===")

possible_labels = [
    "label",
    "Label",
    "Email Type",
    "email_type",
    "class",
    "type",
    "is_phishing"
]

label_column = next(
    (col for col in possible_labels if col in df.columns),
    None
)

if label_column:
    print(f"Columna identificada: {label_column}")
    print(df[label_column].value_counts(dropna=False))
else:
    print("No se identifico automaticamente la columna.")

print("\n=== DUPLICADOS EXACTOS ===")

possible_text = [
    "text",
    "Text",
    "Email Text",
    "email_text",
    "body",
    "content",
    "email"
]

text_column = next(
    (col for col in possible_text if col in df.columns),
    None
)

if text_column:
    print(f"Columna de texto: {text_column}")

    texts = df[text_column].fillna("").astype(str).str.strip()

    print(f"Textos vacios: {(texts == '').sum()}")
    print(f"Textos duplicados: {texts.duplicated().sum()}")
    print(f"Textos unicos: {texts.nunique()}")
else:
    print("No se identifico automaticamente la columna.")

print("\nInspeccion finalizada")
