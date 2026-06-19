#!/usr/bin/env python3
"""Generate draft_report.pdf with embedded PII for the redaction task."""

import fitz  # PyMuPDF
from pathlib import Path

def create_draft_report():
    # Ensure environment/data/ exists
    data_dir = Path("environment/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = data_dir / "draft_report.pdf"
    
    doc = fitz.open()

    # --- Page 1: Cover / Header ---
    page1 = doc.new_page(width=595, height=842)  # A4
    page1.insert_text(
        (72, 80),
        "DATA INTELLIGENCE DIVISION",
        fontsize=18,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 115),
        "Quarterly Analysis Report — Q3 2024",
        fontsize=14,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 160),
        "Project Reference: PROJECT-X7749-ALPHA",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 200),
        "Lead Analyst: Dr. Eleanor Voss",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 225),
        "Contact: evoss@dataintel.internal",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 260),
        "Co-Analyst: Marcus Thibodeau",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 285),
        "Contact: m.thibodeau@dataintel.internal",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 320),
        "Data Scientist: Priya Nandakumar",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 345),
        "Contact: p.nandakumar@dataintel.internal",
        fontsize=12,
        fontname="helv",
        color=(0, 0, 0),
    )
    page1.insert_text(
        (72, 400),
        "CONFIDENTIAL — INTERNAL USE ONLY",
        fontsize=11,
        fontname="helv",
        color=(0.5, 0, 0),
    )

    # --- Page 2: Executive Summary ---
    page2 = doc.new_page(width=595, height=842)
    page2.insert_text(
        (72, 80),
        "1. Executive Summary",
        fontsize=16,
        fontname="helv",
        color=(0, 0, 0),
    )
    body2 = (
        "This report summarises the findings of the Q3 2024 analysis cycle conducted\n"
        "under PROJECT-X7749-ALPHA. The team, led by Dr. Eleanor Voss, evaluated\n"
        "three primary data pipelines for throughput and accuracy.\n\n"
        "Key findings indicate a 14% improvement in model accuracy compared to Q2.\n"
        "Marcus Thibodeau contributed the feature-engineering pipeline, while\n"
        "Priya Nandakumar developed the validation framework.\n\n"
        "All queries regarding this report should be directed to\n"
        "evoss@dataintel.internal or m.thibodeau@dataintel.internal."
    )
    page2.insert_text(
        (72, 120),
        body2,
        fontsize=11,
        fontname="helv",
        color=(0, 0, 0),
    )

    # --- Page 3: Methodology ---
    page3 = doc.new_page(width=595, height=842)
    page3.insert_text(
        (72, 80),
        "2. Methodology",
        fontsize=16,
        fontname="helv",
        color=(0, 0, 0),
    )
    body3 = (
        "The methodology employed in PROJECT-X7749-ALPHA follows the standard\n"
        "Data Intelligence Division protocol established in 2022.\n\n"
        "Phase 1 — Data Ingestion: Managed by Marcus Thibodeau.\n"
        "Phase 2 — Feature Engineering: Supervised by Dr. Eleanor Voss.\n"
        "Phase 3 — Model Validation: Executed by Priya Nandakumar.\n\n"
        "For technical questions contact p.nandakumar@dataintel.internal.\n\n"
        "Statistical methods included bootstrap resampling (n=10000) and\n"
        "cross-validation with 5 folds. All computations were performed on\n"
        "the division's internal cluster. Results are reproducible given\n"
        "the seed values documented in Appendix B."
    )
    page3.insert_text(
        (72, 120),
        body3,
        fontsize=11,
        fontname="helv",
        color=(0, 0, 0),
    )

    # --- Page 4: Results ---
    page4 = doc.new_page(width=595, height=842)
    page4.insert_text(
        (72, 80),
        "3. Results and Discussion",
        fontsize=16,
        fontname="helv",
        color=(0, 0, 0),
    )
    body4 = (
        "Results from PROJECT-X7749-ALPHA demonstrate statistically significant\n"
        "improvements across all three pipeline benchmarks.\n\n"
        "Table 1 summarises precision, recall, and F1 scores for each model variant.\n"
        "The ensemble model proposed by Dr. Eleanor Voss achieved the highest F1\n"
        "score of 0.923, surpassing the baseline by 0.087 points.\n\n"
        "The feature set curated by Marcus Thibodeau reduced dimensionality by 38%\n"
        "without sacrificing predictive power. Priya Nandakumar's validation suite\n"
        "confirmed that no data leakage occurred during training.\n\n"
        "These results will be presented at the internal review on 15 October 2024.\n"
        "Attendees should contact evoss@dataintel.internal to register."
    )
    page4.insert_text(
        (72, 120),
        body4,
        fontsize=11,
        fontname="helv",
        color=(0, 0, 0),
    )

    # Set metadata with PII in it too
    doc.set_metadata({
        "title": "Q3 2024 Analysis Report — PROJECT-X7749-ALPHA",
        "author": "Dr. Eleanor Voss",
        "subject": "Data Intelligence Division Internal Report",
        "creator": "DataIntel Reporting Suite",
        "producer": "DataIntel Reporting Suite v3.1",
        "keywords": "PROJECT-X7749-ALPHA, Marcus Thibodeau, Priya Nandakumar",
    })

    doc.save(str(output_path), garbage=4, deflate=True)
    doc.close()
    print(f"Created: {output_path} (4 pages with embedded PII)")


if __name__ == "__main__":
    create_draft_report()
