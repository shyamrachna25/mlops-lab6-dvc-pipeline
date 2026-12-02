import json
import pickle
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score

MODEL_PATH = "model/model.pkl"
SCALER_PATH = "model/scaler.pkl"
TEST_PATH = "data/prepared/test.csv"
METRICS_PATH = "metrics.json"


def main():
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)

    df = pd.read_csv(TEST_PATH)
    X_test = df.drop("Clicked on Ad", axis=1)
    y_test = df["Clicked on Ad"]

    X_test_scaled = scaler.transform(X_test)
    predictions = model.predict(X_test_scaled)
    probabilities = model.predict_proba(X_test_scaled)[:, 1]

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
    }

    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Evaluation metrics: {metrics}")


if __name__ == "__main__":
    main()