from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
from io import BytesIO
import re
import sys

import pandas as pd
from sklearn.model_selection import train_test_split

# Ejecutar desde cualquier carpeta: las rutas se calculan desde este archivo.
ML_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ML_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

MEAJOR_URL = (
    "https://zenodo.org/records/18471483/files/"
    "meajor_cleaned_preprocessed.csv?download=1"
)
ENRON_URL = (
    "https://github.com/MWiechmann/enron_spam_data/"
    "raw/refs/heads/master/enron_spam_data.zip"
)

def download(url: str, destination: Path) -> None:
    if destination.exists() and destination.stat().st_size > 1024:
        print(f"[EXISTE] {destination.name}; se conserva la descarga existente.")
        return

    print(f"[DESCARGA] {url}")
    request = Request(url, headers={"User-Agent": "EmailThreatAnalyzer/1.0"})
    with urlopen(request, timeout=90) as response, destination.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    if destination.stat().st_size < 1024:
        raise RuntimeError(f"La descarga parece incompleta: {destination}")
    print(f"[OK] {destination.name}: {destination.stat().st_size:,} bytes")

def normalized_text(series):
    return (
        series.fillna("").astype(str).str.casefold()
        .str.replace(r"\s+", " ", regex=True).str.strip()
    )

def split_three(df, label_col, seed=42):
    # 70% train, 15% validation, 15% test, estratificado.
    train, temp = train_test_split(
        df, test_size=0.30, random_state=seed,
        stratify=df[label_col]
    )
    validation, test = train_test_split(
        temp, test_size=0.50, random_state=seed,
        stratify=temp[label_col]
    )
    return (
        train.reset_index(drop=True),
        validation.reset_index(drop=True),
        test.reset_index(drop=True),
    )

def find_column(df, name):
    lookup = {str(c).strip().casefold(): c for c in df.columns}
    return lookup.get(name.casefold())

def prepare_meajor():
    source_file = RAW_DIR / "meajor_cleaned_preprocessed.csv"
    download(MEAJOR_URL, source_file)

    print("[LECTURA] MEAJOR (puede tardar; el CSV es grande).")
    df = pd.read_csv(source_file, low_memory=False)

    subject_col = find_column(df, "subject")
    body_col = find_column(df, "body")
    label_col = find_column(df, "label")
    source_col = find_column(df, "source")
    language_col = find_column(df, "language")

    missing = [
        name for name, col in [
            ("subject", subject_col), ("body", body_col),
            ("label", label_col), ("source", source_col),
            ("language", language_col)
        ] if col is None
    ]
    if missing:
        raise ValueError(
            "MEAJOR no contiene las columnas esperadas: "
            + ", ".join(missing)
            + f". Columnas encontradas: {list(df.columns)}"
        )

    clean = pd.DataFrame({
        "subject": df[subject_col].fillna("").astype(str),
        "body": df[body_col].fillna("").astype(str),
        "label": pd.to_numeric(df[label_col], errors="coerce"),
        "source": df[source_col].fillna("unknown").astype(str),
        "language": df[language_col].fillna("unknown").astype(str),
    })

    clean = clean.dropna(subset=["label"]).copy()
    clean = clean[clean["label"].isin([0, 1])].copy()
    clean["label"] = clean["label"].astype(int)
    clean["_key"] = (
        normalized_text(clean["subject"]) + " " +
        normalized_text(clean["body"])
    ).str.strip()
    clean = clean[clean["_key"] != ""].copy()

    # Si el mismo mensaje aparece con etiquetas opuestas, se elimina
    # el grupo completo para evitar etiquetas contradictorias.
    conflicts = clean.groupby("_key")["label"].nunique()
    conflict_keys = set(conflicts[conflicts > 1].index)
    if conflict_keys:
        clean = clean[~clean["_key"].isin(conflict_keys)].copy()

    clean = clean.drop_duplicates(subset=["_key"]).drop(columns=["_key"])
    clean = clean.reset_index(drop=True)

    if clean["label"].nunique() != 2:
        raise ValueError("MEAJOR debe contener ambas clases (0 y 1).")

    clean.to_csv(
        PROCESSED_DIR / "meajor_clean.csv",
        index=False, encoding="utf-8"
    )
    clean.to_csv(
        PROCESSED_DIR / "meajor_ready.csv",
        index=False, encoding="utf-8"
    )

    train, val, test = split_three(clean, "label")
    # Los archivos de phishing usan el esquema exacto del trainer actual.
    columns = ["subject", "body", "label", "source"]
    train[columns].to_csv(PROCESSED_DIR / "phishing_train.csv", index=False)
    val[columns].to_csv(PROCESSED_DIR / "phishing_validation.csv", index=False)
    test[columns].to_csv(PROCESSED_DIR / "phishing_test.csv", index=False)

    print("\n[MEAJOR] Preparación completada")
    print(f"Registros limpios: {len(clean):,}")
    print("Distribución:", clean["label"].value_counts().sort_index().to_dict())
    print(f"Train/validation/test: {len(train):,}/{len(val):,}/{len(test):,}")

def prepare_ham_spam():
    archive_file = RAW_DIR / "enron_spam_data.zip"
    download(ENRON_URL, archive_file)

    with ZipFile(archive_file) as archive:
        csv_members = [n for n in archive.namelist()
                       if n.lower().endswith(".csv")]
        if not csv_members:
            raise RuntimeError("El ZIP de Enron no contiene ningún CSV.")
        # El repositorio publica el CSV consolidado; se elige el más probable.
        member = next(
            (n for n in csv_members if "enron_spam_data" in n.lower()),
            csv_members[0]
        )
        print(f"[LECTURA] {member}")
        with archive.open(member) as f:
            original = pd.read_csv(f, encoding="ISO-8859-1")

    text_col = find_column(original, "text")
    subject_col = find_column(original, "Subject")
    message_col = find_column(original, "Message")
    label_col = find_column(original, "Spam/Ham")

    if text_col is not None and find_column(original, "label") is not None:
        text = original[text_col].fillna("").astype(str)
        labels = original[find_column(original, "label")]
    elif subject_col is not None and message_col is not None and label_col is not None:
        text = (
            original[subject_col].fillna("").astype(str) + "\n" +
            original[message_col].fillna("").astype(str)
        )
        labels = original[label_col]
    else:
        raise ValueError(
            f"Formato Enron no reconocido. Columnas: {list(original.columns)}"
        )

    mapped = labels.astype(str).str.strip().str.casefold().map({
        "ham": 0, "0": 0, "legitimate": 0, "legit": 0,
        "spam": 1, "1": 1
    })
    data = pd.DataFrame({"text": text, "label": mapped})
    data = data.dropna(subset=["label"]).copy()
    data["label"] = data["label"].astype(int)
    data["_key"] = normalized_text(data["text"])
    data = data[data["_key"] != ""].drop_duplicates("_key")
    data = data.drop(columns=["_key"]).reset_index(drop=True)

    if data["label"].nunique() != 2:
        raise ValueError("HAM/SPAM debe contener ambas clases (0 y 1).")

    # Guardar una copia normalizada de todo el conjunto en raw.
    data.to_csv(RAW_DIR / "ham_spam.csv", index=False, encoding="utf-8")

    train, val, test = split_three(data, "label")
    train.to_csv(PROCESSED_DIR / "train.csv", index=False)
    val.to_csv(PROCESSED_DIR / "validation.csv", index=False)
    test.to_csv(PROCESSED_DIR / "test.csv", index=False)

    print("\n[HAM/SPAM] Preparación completada")
    print(f"Registros limpios: {len(data):,}")
    print("Distribución:", data["label"].value_counts().sort_index().to_dict())
    print(f"Train/validation/test: {len(train):,}/{len(val):,}/{len(test):,}")

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print("=== RECONSTRUCCIÓN DE DATASETS ===")
    print("Fuentes: MeAJOR (Zenodo) y Enron-Spam (GitHub)")
    prepare_meajor()
    prepare_ham_spam()
    print("\n=== PROCESO COMPLETADO ===")
    print(f"Datos procesados: {PROCESSED_DIR}")
    print("Ahora puedes ejecutar los scripts train_* y finalize_*.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        raise
