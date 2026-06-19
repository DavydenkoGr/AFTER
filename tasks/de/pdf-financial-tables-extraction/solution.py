#!/usr/bin/env python3
"""Extract PDF financial tables, deduplicate headers, cast numerics, load into DuckDB."""

import pdfplumber
import pandas as pd
import duckdb
import csv
import os

PDF_PATH = "../environment/data/financial_report.pdf"
DB_PATH = "financial_data.duckdb"
SUMMARY_PATH = "summary.csv"

NUMERIC_COLS = ["Q1", "Q2", "Q3", "Q4", "Annual Total"]


def extract_tables_from_pdf(pdf_path: str) -> pd.DataFrame:
    """Extract all tables from the PDF, deduplicating repeated header rows."""
    frames = []
    header = None

    with pdfplumber.open(pdf_path) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            for table in page.extract_tables():
                if not table or len(table) < 2:
                    continue

                # First table sets the canonical header
                if header is None:
                    header = table[0]
                    data_rows = table[1:]
                else:
                    # Check if first row is a repeated header and skip it
                    if table[0] == header:
                        data_rows = table[1:]
                    else:
                        data_rows = table

                if not data_rows:
                    continue

                df = pd.DataFrame(data_rows, columns=header)
                df["source_page"] = page_no
                frames.append(df)

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    return combined


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Strip footnote/empty rows, cast numeric columns, drop source_page."""
    if df.empty:
        return df

    # Drop rows where the Company column is blank or starts with '*'
    company_col = "Company"
    if company_col in df.columns:
        # Remove rows where Company is None, empty, or starts with '*'
        df = df[df[company_col].notna()]
        df = df[df[company_col].str.strip() != ""]
        df = df[~df[company_col].str.strip().str.startswith("*")]

    # Also drop rows where ALL cells are empty/None
    df = df.dropna(how="all")

    # Drop the source_page helper column if present
    if "source_page" in df.columns:
        df = df.drop(columns=["source_page"])

    # Cast numeric columns
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows where any numeric column failed to cast
    df = df.dropna(subset=[c for c in NUMERIC_COLS if c in df.columns])

    df = df.reset_index(drop=True)
    return df


def load_to_duckdb(df: pd.DataFrame, db_path: str) -> None:
    """Load the cleaned DataFrame into DuckDB table 'quarterly_revenue'."""
    if os.path.exists(db_path):
        os.remove(db_path)

    con = duckdb.connect(db_path)
    con.execute("""
        CREATE TABLE quarterly_revenue (
            Company VARCHAR,
            Q1 DOUBLE,
            Q2 DOUBLE,
            Q3 DOUBLE,
            Q4 DOUBLE,
            "Annual Total" DOUBLE
        )
    """)
    con.execute("INSERT INTO quarterly_revenue SELECT * FROM df")
    con.close()


def write_summary_csv(df: pd.DataFrame, summary_path: str) -> None:
    """Write column-wise sums of numeric columns to a CSV."""
    sums = {}
    for col in NUMERIC_COLS:
        if col in df.columns:
            sums[col] = round(float(df[col].sum()), 2)

    with open(summary_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=NUMERIC_COLS)
        writer.writeheader()
        writer.writerow(sums)


def main():
    print(f"Extracting tables from {PDF_PATH}...")
    raw_df = extract_tables_from_pdf(PDF_PATH)
    print(f"Raw rows extracted: {len(raw_df)}")

    clean_df = clean_dataframe(raw_df)
    print(f"Clean rows after deduplication and filtering: {len(clean_df)}")
    print(clean_df.dtypes)

    load_to_duckdb(clean_df, DB_PATH)
    print(f"Loaded {len(clean_df)} rows into {DB_PATH}::quarterly_revenue")

    write_summary_csv(clean_df, SUMMARY_PATH)
    print(f"Summary written to {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
