
import csv
from pathlib import Path
from itertools import islice
from datasets import load_dataset
from collections import Counter

# Configuracion
DATASET_NAME = "AlignmentResearch/EnronSpam"
SAMPLE_SIZE = 2000

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "enron_clean.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=== PREPARACION DE ENRONSPAM ===")

# Descargar una muestra del conjunto de entrenamiento
dataset = load_dataset(
    DATASET_NAME,
    split="train",
    streaming=True
)

sample = list(islice(dataset, SAMPLE_SIZE))

# Eliminar registros vacios, invalidos y duplicados
seen = set()
clean_records = []
duplicates = 0
invalid = 0

for row in sample:
    content = row.get("content", [])
    label = row.get("clf_label")

    if isinstance(content, list):
        text = " ".join(str(item) for item in content)
    elif isinstance(content, str):
        text = content
    else:
        text = ""

    text = text.strip()

    if not text or label not in (0, 1):
        invalid += 1
        continue

    if text in seen:
        duplicates += 1
        continue

    seen.add(text)

    clean_records.append({
        "text": text,
        "label": label
    })

# Guardar CSV limpio
with OUTPUT_FILE.open(
    "w",
    encoding="utf-8",
    newline=""
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=["text", "label"]
    )

    writer.writeheader()
    writer.writerows(clean_records)

# Mostrar resultados
counts = Counter(
    record["label"]
    for record in clean_records
)

print(f"Registros originales: {len(sample)}")
print(f"Registros descartados por invalidos: {invalid}")
print(f"Duplicados eliminados: {duplicates}")
print(f"Registros finales: {len(clean_records)}")

print("\n=== DISTRIBUCION FINAL ===")
print(f"HAM: {counts.get(0, 0)}")
print(f"SPAM: {counts.get(1, 0)}")

print("\nArchivo generado:")
print(OUTPUT_FILE)
