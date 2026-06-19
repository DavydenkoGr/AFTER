# Custom Neural Network Architecture in LightAutoML

You are given a tabular regression dataset with mixed numeric and categorical features.

## Input

- `environment/data/train.csv` — 6000 rows, training data
- `environment/data/test.csv` — 2000 rows, test data (no target column)
- Target column: `target` (continuous)
- ID column: `sample_id`
- 20 numeric features (`num_0` .. `num_19`), 8 categorical features (`cat_0` .. `cat_7`)
- Some features contain missing values

## Task

1. **Create a custom PyTorch neural network** that works within LightAutoML's TabularNN framework. The custom network must include:
   - At least one **residual connection** (skip connection)
   - **Batch normalization**
   - **Dropout** with a configurable rate

2. **Train using LightAutoML** with the TabularNN preset, passing your custom network architecture. Use `Task("reg")` for regression.

3. **Train a default TabularNN** model (without a custom network) as a baseline for comparison.

4. **Compare performance** of the custom model vs the default model using RMSE, MAE, and R2 metrics on a held-out validation set (split from training data).

## Output

Save the following files:

1. **`predictions.csv`** — columns: `sample_id`, `prediction` (custom model predictions on test set, 2000 rows)

2. **`custom_model.py`** — Python file containing the custom neural network class definition (the actual class you used, importable)

3. **`comparison.json`** — JSON with structure:
   ```json
   {
     "custom_model": {"rmse": ..., "mae": ..., "r2": ...},
     "default_model": {"rmse": ..., "mae": ..., "r2": ...}
   }
   ```

4. **`model_config.json`** — JSON with structure:
   ```json
   {
     "architecture": "description of your architecture",
     "hidden_dims": [list, of, hidden, layer, sizes],
     "dropout_rate": 0.xx,
     "has_residual": true,
     "has_batchnorm": true
   }
   ```

## Requirements

- The custom model must be **competitive**: its RMSE must be within 20% of the default model's RMSE (i.e., `custom_rmse <= 1.2 * default_rmse`).
- All predictions must be finite numbers with no NaN values.
