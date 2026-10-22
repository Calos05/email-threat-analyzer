
import csv
from collections import Counter
from pathlib import Path

DATASET = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "Phishing_validation_emails.csv"
)

emails = []
labels = []

with DATASET.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        emails.append(row["Email Text"].strip())
        labels.append(row["Email Type"].strip())

total = len(emails)

empty_emails = sum(not email for email in emails)
empty_labels = sum(not label for label in labels)

duplicates = total - len(set(emails))

conflicting_labels = {}

for email, label in zip(emails, labels):
    conflicting_labels.setdefault(email, set()).add(label)

conflicts = sum(
    len(values) > 1
    for values in conflicting_labels.values()
)

print("=== ANALISIS DEL DATASET ===")
print(f"Total de registros: {total}")
print(f"Correos vacios: {empty_emails}")
print(f"Etiquetas vacias: {empty_labels}")
print(f"Textos duplicados: {duplicates}")
print(f"Textos con etiquetas contradictorias: {conflicts}")

print("\nDistribucion:")
for label, count in Counter(labels).items():
    print(f"{label}: {count}")

print("\nLongitud promedio del texto:")

if total:
    average = sum(len(email) for email in emails) / total
    print(f"{average:.2f} caracteres")
else:
    print("Dataset vacio")

print("\n=== TEXTOS UNICOS POR CATEGORIA ===")

unique_by_label = {}

for email, label in zip(emails, labels):
    if label not in unique_by_label:
        unique_by_label[label] = set()

    unique_by_label[label].add(email)

for label, unique_emails in unique_by_label.items():
    print(f"{label}: {len(unique_emails)} textos unicos")

print("\n=== CORREOS MAS REPETIDOS ===")

counts = Counter(emails)

for position, (email, count) in enumerate(
    counts.most_common(5), start=1
):
    print(f"Correo {position}: {count} repeticiones")
