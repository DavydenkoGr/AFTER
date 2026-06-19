import numpy as np
from sklearn.linear_model import LinearRegression
from openpyxl import Workbook, load_workbook

# 1. Generate synthetic data
np.random.seed(42)
n = 50
X = np.random.uniform(0, 10, n)
y = 2.5 * X + 1.0 + np.random.normal(0, 1.5, n)

# 2. Fit linear regression
X_reshaped = X.reshape(-1, 1)
model = LinearRegression()
model.fit(X_reshaped, y)
predictions = model.predict(X_reshaped)
residuals = y - predictions

# 3. Create workbook
wb = Workbook()
ws = wb.active
ws.title = "Residuals"

# 4. Write headers
ws["A1"] = "Actual"
ws["B1"] = "Predicted"
ws["C1"] = "Residual"
ws["D1"] = "Outlier_Flag"
ws["E1"] = "RMSE"
ws["F1"] = "MAE"

# 5. Write data rows
for i in range(n):
    row = i + 2  # rows 2..51
    ws[f"A{row}"] = float(y[i])
    ws[f"B{row}"] = float(predictions[i])
    ws[f"C{row}"] = float(residuals[i])
    # Outlier flag formula: 1 if |residual| > 2*STDEV of all residuals, else 0
    ws[f"D{row}"] = f"=IF(ABS(C{row})>2*STDEV($C$2:$C$51),1,0)"

# 6. Write RMSE formula using SQRT and SUMXMY2
# RMSE = SQRT(SUMXMY2(actuals, predictions) / n)
ws["E2"] = "=SQRT(SUMXMY2(A2:A51,B2:B51)/50)"

# 7. Write MAE formula using SUMPRODUCT and ABS
# MAE = SUMPRODUCT(ABS(residuals)) / n
ws["F2"] = "=SUMPRODUCT(ABS(C2:C51))/50"

# 8. Save workbook
wb.save("regression_residuals.xlsx")

# 9. Validate by reopening with data_only=False
wb2 = load_workbook("regression_residuals.xlsx", data_only=False)
ws2 = wb2["Residuals"]

# Assert formula cells start with '='
assert isinstance(ws2["E2"].value, str) and ws2["E2"].value.startswith("="), \
    f"E2 should be a formula, got: {ws2['E2'].value}"
assert isinstance(ws2["F2"].value, str) and ws2["F2"].value.startswith("="), \
    f"F2 should be a formula, got: {ws2['F2'].value}"
for i in range(n):
    row = i + 2
    val = ws2[f"D{row}"].value
    assert isinstance(val, str) and val.startswith("="), \
        f"D{row} should be a formula, got: {val}"

print("regression_residuals.xlsx created and validated successfully.")
