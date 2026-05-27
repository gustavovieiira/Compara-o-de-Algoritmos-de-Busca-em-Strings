from __future__ import annotations

import csv
from pathlib import Path


def load_values(path: str | Path, column: str | None = None, limit: int | None = None) -> list[str]:
    data_path = Path(path)
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found: {data_path}")

    if data_path.suffix.lower() == ".csv":
        return _load_csv(data_path, column=column, limit=limit)

    return _load_text(data_path, limit=limit)


def _load_csv(path: Path, column: str | None, limit: int | None) -> list[str]:
    values: list[str] = []
    with path.open("r", encoding="utf-8", newline="") as file:
        sample = file.read(4096)
        file.seek(0)
        try:
            has_header = csv.Sniffer().has_header(sample)
        except csv.Error:
            has_header = True

        if has_header:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                return values

            selected_column = column or ("value" if "value" in reader.fieldnames else reader.fieldnames[0])
            if selected_column not in reader.fieldnames:
                raise ValueError(
                    f"Column '{selected_column}' not found. Available columns: {', '.join(reader.fieldnames)}"
                )

            for row in reader:
                value = (row.get(selected_column) or "").strip()
                if value:
                    values.append(value)
                if limit and len(values) >= limit:
                    break
            return values

        reader = csv.reader(file)
        for row in reader:
            if row:
                value = row[0].strip()
                if value:
                    values.append(value)
            if limit and len(values) >= limit:
                break

    return values


def _load_text(path: Path, limit: int | None) -> list[str]:
    values: list[str] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            value = line.strip()
            if value:
                values.append(value)
            if limit and len(values) >= limit:
                break
    return values

