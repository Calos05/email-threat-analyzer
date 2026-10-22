
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

files = [
    "phishing_train.csv",
    "phishing_validation.csv",
    "phishing_test.csv"
]

total = 0

print("=== VERIFICACION DE DIVISION MEAJOR ===")

for filename in files:
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        usecols=["label", "source"]
    )

    total += len(df)

    print(f"\n=== {filename} ===")
    print(f"Registros: {len(df)}")

    print("\nDistribucion por etiqueta:")
    print(df["label"].value_counts().sort_index())

    print("\nDistribucion por fuente:")
    print(pd.crosstab(df["source"], df["label"]))

print("\n=== RESULTADO FINAL ===")
print(f"Total de registros: {total}")

if total == 102886:
    print("Cantidad total correcta")
else:
    print("ADVERTENCIA: El total no coincide")
