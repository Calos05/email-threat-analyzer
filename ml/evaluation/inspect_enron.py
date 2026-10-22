
from datasets import load_dataset
from collections import Counter
from itertools import islice

DATASET_NAME = "AlignmentResearch/EnronSpam"
SAMPLE_SIZE = 2000

print("=== INSPECCION DE ENRONSPAM ===")

try:
    dataset = load_dataset(
        DATASET_NAME,
        split="train",
        streaming=True
    )

    sample = list(islice(dataset, SAMPLE_SIZE))

    emails = []
    labels = []

    for row in sample:
        content = row.get("content", [])

        if isinstance(content, list):
            text = " ".join(str(item) for item in content)
        elif isinstance(content, str):
            text = content
        else:
            text = ""

        emails.append(text.strip())
        labels.append(row.get("clf_label"))

    total = len(emails)

    empty = sum(not email for email in emails)
    unique = len(set(emails))
    duplicates = total - unique

    label_counts = Counter(labels)

    
    print("\n=== VALIDACION DE ETIQUETAS ===")

    valid_labels = {0, 1}

    invalid_labels = sum(
        label not in valid_labels
        for label in labels
    )

    print(f"Etiquetas no reconocidas: {invalid_labels}")

    print("\n=== DUPLICADOS POR CATEGORIA ===")

    for label in sorted(valid_labels):
        texts = [
            email
            for email, current_label in zip(emails, labels)
            if current_label == label
        ]

        duplicates_by_label = len(texts) - len(set(texts))

        name = "HAM" if label == 0 else "SPAM"

        print(f"{name}: {duplicates_by_label} duplicados")


    email_labels = {}

    for email, label in zip(emails, labels):
        email_labels.setdefault(email, set()).add(label)

    conflicts = sum(
        len(values) > 1
        for values in email_labels.values()
    )

    print(f"Registros analizados: {total}")
    print(f"Correos vacios: {empty}")
    print(f"Correos unicos: {unique}")
    print(f"Duplicados: {duplicates}")
    print(f"Etiquetas contradictorias: {conflicts}")

    print("\n=== DISTRIBUCION ===")

    for label, count in sorted(label_counts.items()):
        name = {
            0: "HAM",
            1: "SPAM"
        }.get(label, "DESCONOCIDA")

        print(f"{name} ({label}): {count}")

    print("\n=== TEXTOS UNICOS POR CATEGORIA ===")

    for label in sorted(label_counts):
        unique_texts = {
            email
            for email, current_label in zip(emails, labels)
            if current_label == label
        }

        print(f"Etiqueta {label}: {len(unique_texts)}")

    print("\n=== LONGITUD PROMEDIO ===")

    if total:
        average = sum(len(email) for email in emails) / total
        print(f"{average:.2f} caracteres")

except Exception as error:
    print("Error:", type(error).__name__)
    print(str(error))
