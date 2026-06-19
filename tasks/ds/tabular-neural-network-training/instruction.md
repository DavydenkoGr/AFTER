# Tabular Neural Network with Preprocessing in LightAutoML

You are given a binary classification dataset with mixed numeric and categorical features.

## Input

- `environment/data/train.csv` — training set (5000 rows)
- `environment/data/test.csv` — test set (1500 rows)
- Target column: `target` (0/1)
- ID column: `sample_id`

The dataset contains 15 numeric features (different scales, some with missing values)
and 5 categorical features.

## Task

Train a tabular neural network using LightAutoML's **TabularNN** preset
(not the default TabularAutoML) with the following configuration:

1. Use the `TabularNN` preset for binary classification.
2. Configure **quantile binning** preprocessing for numeric features with `n_quantiles=32`.
3. Set categorical **embedding dimension** to 16.
4. Use hidden layers of size `[128, 64]`, learning rate `1e-3`, batch size 256, and 20 epochs.
5. Generate predictions (class 1 probabilities) on the test set.

## Output

Save the following files:

1. **`predictions.csv`** — two columns:
   - `sample_id` — from the test set
   - `prediction` — predicted probability for class 1

2. **`model_config.json`** — dictionary with keys:
   - `preset_name` — name of the preset used (should contain "NN")
   - `n_quantiles` — number of quantile bins for numeric features
   - `embedding_dim` — categorical embedding dimension
   - `hidden_size` — list of hidden layer sizes
   - `learning_rate` — learning rate value
   - `n_epochs` — number of training epochs

3. **`metrics.json`** — dictionary with keys:
   - `roc_auc_train` — ROC-AUC on training (out-of-fold) predictions
   - `roc_auc_valid` — ROC-AUC on test predictions
   - `logloss_valid` — log-loss on test predictions

## Requirements

- ROC-AUC on the test set must be above **0.68**.
- You must use the TabularNN preset, not TabularAutoML.
