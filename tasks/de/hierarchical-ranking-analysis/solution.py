import sqlite3
import csv
import json
from pathlib import Path
from scipy import stats
import numpy as np

# Resolve paths relative to script location
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / 'environment' / 'data'
OUTPUT_DIR = Path.cwd()

# Step 1: Load CSV and create SQLite database
db_path = OUTPUT_DIR / 'sales.db'
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY,
        date TEXT,
        region TEXT,
        salesperson TEXT,
        amount REAL
    )
''')

# Load CSV
csv_path = DATA_DIR / 'sales.csv'
with open(csv_path, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cursor.execute(
            'INSERT INTO sales (date, region, salesperson, amount) VALUES (?, ?, ?, ?)',
            (row['date'], row['region'], row['salesperson'], float(row['amount']))
        )

conn.commit()

# Step 2: Use window functions to rank salespersons by cumulative sales
query_ranking = '''
    WITH ranked_sales AS (
        SELECT
            date,
            region,
            salesperson,
            amount,
            SUM(amount) OVER (
                PARTITION BY region, salesperson
                ORDER BY date
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) AS cumulative_sales,
            ROW_NUMBER() OVER (
                PARTITION BY region, salesperson
                ORDER BY date
            ) AS row_num
        FROM sales
    ),
    final_cumulative AS (
        SELECT
            region,
            salesperson,
            MAX(cumulative_sales) AS cumulative_sales
        FROM ranked_sales
        GROUP BY region, salesperson
    ),
    ranked_by_region AS (
        SELECT
            region,
            salesperson,
            cumulative_sales,
            ROW_NUMBER() OVER (
                PARTITION BY region
                ORDER BY cumulative_sales DESC
            ) AS rank_in_region
        FROM final_cumulative
    )
    SELECT region, salesperson, cumulative_sales
    FROM ranked_by_region
    WHERE rank_in_region = 1
    ORDER BY region
'''

cursor.execute(query_ranking)
top_ranked = cursor.fetchall()

top_ranked_list = [
    {
        'region': row[0],
        'salesperson': row[1],
        'cumulative_sales': round(row[2], 2)
    }
    for row in top_ranked
]

# Step 3: Extract transaction amounts for top-ranked vs others
top_ranked_names = set((row[0], row[1]) for row in top_ranked)

query_all_amounts = 'SELECT region, salesperson, amount FROM sales ORDER BY region, salesperson'
cursor.execute(query_all_amounts)
all_transactions = cursor.fetchall()

top_ranked_amounts = []
other_amounts = []

for region, salesperson, amount in all_transactions:
    if (region, salesperson) in top_ranked_names:
        top_ranked_amounts.append(amount)
    else:
        other_amounts.append(amount)

conn.close()

# Step 4: Normality checks using Shapiro-Wilk
top_ranked_amounts = np.array(top_ranked_amounts)
other_amounts = np.array(other_amounts)

shapiro_top = stats.shapiro(top_ranked_amounts)
shapiro_other = stats.shapiro(other_amounts)

top_ranked_normal = shapiro_top.pvalue >= 0.05
other_normal = shapiro_other.pvalue >= 0.05

# Step 5: Choose and run appropriate statistical test
if top_ranked_normal and other_normal:
    # Both normal: use t-test
    test_result = stats.ttest_ind(top_ranked_amounts, other_amounts, equal_var=False)
    test_name = 'ttest_ind'
    p_value = test_result.pvalue

    # Compute Cohen's d
    n1, n2 = len(top_ranked_amounts), len(other_amounts)
    var1, var2 = top_ranked_amounts.var(ddof=1), other_amounts.var(ddof=1)
    pooled_sd = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    cohens_d = (top_ranked_amounts.mean() - other_amounts.mean()) / pooled_sd
    effect_size = round(cohens_d, 4)
    effect_size_name = "Cohen's d"
    test_justification = "Both groups approximately normal (p >= 0.05); parametric t-test (Welch) used."
else:
    # At least one non-normal: use Mann-Whitney U
    test_result = stats.mannwhitneyu(top_ranked_amounts, other_amounts, alternative='two-sided')
    test_name = 'mannwhitneyu'
    p_value = test_result.pvalue

    # Compute Cliff's delta
    u_stat = test_result.statistic
    n1, n2 = len(top_ranked_amounts), len(other_amounts)
    cliffs_delta = 2 * u_stat / (n1 * n2) - 1
    effect_size = round(cliffs_delta, 4)
    effect_size_name = "Cliff's delta"
    test_justification = f"Normality violated (top_ranked p={round(shapiro_top.pvalue, 4)}, other p={round(shapiro_other.pvalue, 4)}); non-parametric Mann-Whitney U test used."

# Step 6: Compile results
results = {
    'top_ranked_salespersons': top_ranked_list,
    'statistical_test': {
        'test_name': test_name,
        'p_value': round(p_value, 4),
        'effect_size': effect_size,
        'effect_size_name': effect_size_name,
        'top_ranked_mean': round(float(top_ranked_amounts.mean()), 2),
        'other_mean': round(float(other_amounts.mean()), 2),
        'top_ranked_n': int(len(top_ranked_amounts)),
        'other_n': int(len(other_amounts))
    },
    'normality_checks': {
        'top_ranked_shapiro_p': round(shapiro_top.pvalue, 4),
        'other_shapiro_p': round(shapiro_other.pvalue, 4),
        'top_ranked_normal': bool(top_ranked_normal),
        'other_normal': bool(other_normal),
        'normality_threshold': 0.05
    },
    'test_justification': test_justification
}

# Write results to JSON
output_path = OUTPUT_DIR / 'results.json'
with open(output_path, 'w') as f:
    json.dump(results, f, indent=2)

print(f"Results written to {output_path}")