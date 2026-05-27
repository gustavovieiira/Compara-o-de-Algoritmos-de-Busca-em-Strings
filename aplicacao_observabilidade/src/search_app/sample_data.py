from __future__ import annotations

import csv
import random
from pathlib import Path


NAMES = [
    "ana",
    "bruno",
    "carla",
    "diego",
    "elisa",
    "felipe",
    "giovana",
    "henrique",
    "isabela",
    "joao",
]

CITIES = [
    "campinas",
    "curitiba",
    "florianopolis",
    "goiania",
    "recife",
    "salvador",
    "santos",
    "sao-paulo",
]


def generate_dataset(path: str | Path, size: int = 50_000, seed: int = 42) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rng = random.Random(seed)
    rows = []
    for index in range(size):
        name = rng.choice(NAMES)
        city = rng.choice(CITIES)
        value = f"cliente-{index:06d}-{name}-{city}"
        rows.append(
            {
                "value": value,
                "name": name,
                "city": city,
                "score": str(rng.randint(1, 1000)),
            }
        )

    rng.shuffle(rows)

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["value", "name", "city", "score"])
        writer.writeheader()
        writer.writerows(rows)

    return output_path

