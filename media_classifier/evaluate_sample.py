"""Evaluate catalogue coverage for an article JSON file."""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from .catalogue import create_tables, load_catalogue
from .classifier import classify_source

ROOT = Path(__file__).resolve().parents[1]
SUPPORTED_TYPES = {"Legacy Media", "Digital Native", "Creator & Community"}


def evaluate(sample_path: Path) -> Counter:
    articles = json.loads(sample_path.read_text(encoding="utf-8"))
    with sqlite3.connect(":memory:") as connection:
        create_tables(connection)
        load_catalogue(connection, ROOT / "Catalogue.csv")
        counts = Counter(
            classify_source(connection, article.get("url"), article.get("source"))
            for article in articles
        )
    return counts


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m media_classifier.evaluate_sample PATH_TO_ARTICLES_JSON")
    sample = Path(sys.argv[1])
    counts = evaluate(sample)
    total = sum(counts.values())
    categorized = sum(counts.get(source_type, 0) for source_type in SUPPORTED_TYPES)
    no_name = counts.get(None, 0)
    publisher_names = total - categorized - no_name
    print(f"Articles: {total}")
    print(f"Supported categories: {categorized}")
    print(f"Publisher-name results: {publisher_names}")
    print(f"No publisher name: {no_name}")
    for category in sorted((value for value in counts if value is not None)):
        print(f"{category}: {counts[category]}")


if __name__ == "__main__":
    main()
