#!/usr/bin/env python3
"""Extract Q&A pairs from qa_benchmark.pdf and write golden_set.json."""

import json
import pdfplumber

HEADER = ("Question", "Answer")


def extract_golden_set(pdf_path: str) -> list[dict]:
    records: list[dict] = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            for table in tables:
                if not table:
                    continue
                for row in table:
                    if row is None:
                        continue
                    # Normalise: take first two columns, strip whitespace
                    if len(row) < 2:
                        continue
                    q = (row[0] or "").strip()
                    a = (row[1] or "").strip()

                    # Skip blank rows
                    if not q or not a:
                        continue

                    # Skip repeated header rows
                    if q == "Question" and a == "Answer":
                        continue

                    records.append({"question": q, "answer": a, "page": page_no})

    return records


def main() -> None:
    records = extract_golden_set("../environment/data/qa_benchmark.pdf")
    with open("golden_set.json", "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)
    print(f"Written {len(records)} records to golden_set.json")


if __name__ == "__main__":
    main()
