#!/usr/bin/env python3
"""Redact PII from draft_report.pdf and save as redacted_report.pdf."""

import sys
import fitz  # PyMuPDF

INPUT_PDF = "../environment/data/draft_report.pdf"
OUTPUT_PDF = "redacted_report.pdf"

PII_NEEDLES = [
    "Dr. Eleanor Voss",
    "Marcus Thibodeau",
    "Priya Nandakumar",
    "evoss@dataintel.internal",
    "m.thibodeau@dataintel.internal",
    "p.nandakumar@dataintel.internal",
    "PROJECT-X7749-ALPHA",
]


def redact_pdf(input_path: str, output_path: str, needles: list[str]) -> None:
    doc = fitz.open(input_path)

    total_redactions = 0
    for page in doc:
        for needle in needles:
            hits = page.search_for(needle)
            for rect in hits:
                page.add_redact_annot(rect, fill=(0, 0, 0))
                total_redactions += 1
        page.apply_redactions()

    # Strip all metadata
    doc.set_metadata({})

    # Save with maximum garbage collection to ensure content streams are rewritten
    doc.save(output_path, garbage=4, deflate=True)
    doc.close()

    print(f"Redacted {total_redactions} occurrences across all pages.")
    print(f"Saved redacted PDF to: {output_path}")

    # Verification step: reopen and confirm no needle appears
    verify_doc = fitz.open(output_path)
    found_pii = []
    for page in verify_doc:
        text = page.get_text()
        for needle in needles:
            if needle in text:
                found_pii.append(needle)
    verify_doc.close()

    if found_pii:
        print(f"WARNING: PII still found after redaction: {found_pii}", file=sys.stderr)
        sys.exit(1)
    else:
        print("Verification passed: no PII found in redacted PDF.")


if __name__ == "__main__":
    redact_pdf(INPUT_PDF, OUTPUT_PDF, PII_NEEDLES)
