#!/usr/bin/env python3
"""Generate model_report.pdf with a feature importance table."""

import random
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import json

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

random.seed(42)

# 20 features with importance scores
feature_names = [
    "age", "income", "credit_score", "debt_ratio", "employment_years",
    "num_accounts", "loan_amount", "interest_rate", "payment_history",
    "num_late_payments", "savings_balance", "monthly_expenses",
    "num_dependents", "education_level", "home_ownership",
    "vehicle_ownership", "insurance_score", "tax_returns",
    "investment_portfolio", "utility_payments"
]

# Deterministic importance scores
raw_scores = [round(random.uniform(0.01, 0.35), 4) for _ in range(20)]
# Normalize so they sum to 1
total = sum(raw_scores)
importance_scores = [round(s / total, 4) for s in raw_scores]

def build_pdf():
    doc = SimpleDocTemplate(
        str(_ENV_DATA / "model_report.pdf"),
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=inch,
        bottomMargin=inch
    )
    styles = getSampleStyleSheet()
    story = []

    # Title page content
    story.append(Paragraph("Model Evaluation Report", styles['Title']))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        "This report summarizes the performance and feature importance of the "
        "trained gradient boosting classifier. The model was trained on a "
        "financial risk dataset with 20 input features.",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.2*inch))

    # Some filler text to simulate multi-column-like content
    story.append(Paragraph("Model Performance Metrics", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    metrics_data = [
        ["Metric", "Value"],
        ["Accuracy", "0.8734"],
        ["Precision", "0.8612"],
        ["Recall", "0.8801"],
        ["F1 Score", "0.8705"],
        ["AUC-ROC", "0.9123"],
    ]
    metrics_table = Table(metrics_data, colWidths=[2.5*inch, 2.5*inch])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(metrics_table)
    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph(
        "Section 2: Confusion Matrix and Classification Report",
        styles['Heading2']
    ))
    story.append(Paragraph(
        "The confusion matrix shows the breakdown of true positives, "
        "false positives, true negatives, and false negatives across "
        "the test set of 5,000 samples.",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.2*inch))

    # Page break before feature importance
    story.append(PageBreak())

    story.append(Paragraph("Feature Importance Analysis", styles['Heading1']))
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph(
        "The table below lists all 20 features along with their normalized "
        "importance scores as computed by the model's built-in feature "
        "importance mechanism (mean decrease in impurity).",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.2*inch))

    # Feature importance table
    fi_data = [["Feature", "Importance", "Rank"]]
    # Sort by importance descending for the PDF display
    sorted_features = sorted(
        zip(feature_names, importance_scores),
        key=lambda x: x[1],
        reverse=True
    )
    for rank, (feat, imp) in enumerate(sorted_features, start=1):
        fi_data.append([feat, str(imp), str(rank)])

    # Add a footnote row (should be discarded)
    fi_data.append(["", "* Normalized scores", ""])
    fi_data.append(["Note: scores may not sum to exactly 1.0 due to rounding.", "", ""])

    fi_table = Table(fi_data, colWidths=[2.8*inch, 1.8*inch, 1.0*inch])
    fi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.lightgrey]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(fi_table)
    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph(
        "Section 4: Recommendations",
        styles['Heading2']
    ))
    story.append(Paragraph(
        "Based on the feature importance analysis, the top features should "
        "be prioritized for data quality monitoring and feature engineering "
        "in future model iterations.",
        styles['Normal']
    ))

    doc.build(story)
    print("Created: model_report.pdf")

    # Also save ground truth for test verification
    top10 = [(feat, imp) for feat, imp in sorted_features[:10]]
    _TESTS = _TASK_ROOT / "tests"
    _TESTS.mkdir(parents=True, exist_ok=True)
    with open(_TESTS / ".ground_truth.json", "w") as f:
        json.dump(top10, f)
    print("Created: tests/.ground_truth.json")

build_pdf()
