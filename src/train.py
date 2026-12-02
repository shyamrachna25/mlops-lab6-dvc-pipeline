import pickle
import yaml
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

TRAIN_PATH = "data/prepared/train.csv"
MODEL_PATH = "model/model.pkl"
SCALER_PATH = "model/scaler.pkl"


def main():
    with open("params.yaml") as f:
        params = yaml.safe_load(f)["train"]

    df = pd.read_csv(TRAIN_PATH)
    X_train = df.drop("Clicked on Ad", axis=1)
    y_train = df["Clicked on Ad"]

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    model = LogisticRegression(C=params["C"], max_iter=1000)
    model.fit(X_train_scaled, y_train)

    import os
    os.makedirs("model", exist_ok=True)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    with open(SCALER_PATH, "wb") as f:
        pickle.dump(scaler, f)

    print(f"Trained LogisticRegression (C={params['C']}) on {len(X_train)} rows.")


if __name__ == "__main__":
    main()