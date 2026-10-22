
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "data" / "processed" / "enron_clean.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

# Verificar archivo
if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"No se encontro el archivo: {INPUT_FILE}"
    )

print("=== DIVISION DEL DATASET ===")

# Cargar datos
df = pd.read_csv(INPUT_FILE)

# Validar columnas
if not {"text", "label"}.issubset(df.columns):
    raise ValueError("Faltan columnas text o label")

# Validar etiquetas y contenido
if df[["text", "label"]].isna().any().any():
    raise ValueError("Se encontraron valores vacios")

if not df["label"].isin([0, 1]).all():
    raise ValueError("Se encontraron etiquetas invalidas")

if df["text"].duplicated().any():
    raise ValueError("Existen textos duplicados")

print(f"Registros disponibles: {len(df)}")

# Primera division: 70% entrenamiento
# y 30% para validacion y prueba
train, temp = train_test_split(
    df,
    test_size=0.30,
    random_state=42,
    stratify=df["label"]
)

# Segunda division: 15% validacion
# y 15% prueba del total
validation, test = train_test_split(
    temp,
    test_size=0.50,
    random_state=42,
    stratify=temp["label"]
)

# Verificar que no compartan textos
train_texts = set(train["text"])
validation_texts = set(validation["text"])
test_texts = set(test["text"])

assert not train_texts & validation_texts
assert not train_texts & test_texts
assert not validation_texts & test_texts

assert len(train) + len(validation) + len(test) == len(df)

# Guardar conjuntos
datasets = {
    "train.csv": train,
    "validation.csv": validation,
    "test.csv": test
}

for filename, data in datasets.items():
    output = OUTPUT_DIR / filename

    data.to_csv(
        output,
        index=False,
        encoding="utf-8"
    )

    print(f"\n{filename}")
    print(f"Registros: {len(data)}")
    print(f"HAM: {(data['label'] == 0).sum()}")
    print(f"SPAM: {(data['label'] == 1).sum()}")

print("\nDivision completada correctamente")
print("No se encontraron textos compartidos entre conjuntos")
