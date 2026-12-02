import os
import yaml
import pandas as pd
from sklearn.model_selection import train_test_split

RAW_DATA_PATH = "data/advertising.csv"
OUT_DIR = "data/prepared"


def main():
    with open("params.yaml") as f:
        params = yaml.safe_load(f)["prepare"]

    df = pd.read_csv(RAW_DATA_PATH)

    X = df.drop(
        ["Timestamp", "Clicked on Ad", "Ad Topic Line", "City", "Country"],
        axis=1,
    )
    y = df["Clicked on Ad"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=params["test_size"],
        random_state=params["random_state"],
    )

    os.makedirs(OUT_DIR, exist_ok=True)

    train_df = X_train.copy()
    train_df["Clicked on Ad"] = y_train.values
    test_df = X_test.copy()
    test_df["Clicked on Ad"] = y_test.values

    train_df.to_csv(os.path.join(OUT_DIR, "train.csv"), index=False)
    test_df.to_csv(os.path.join(OUT_DIR, "test.csv"), index=False)

    print(f"Prepared {len(train_df)} training rows, {len(test_df)} test rows "
          f"(test_size={params['test_size']}, random_state={params['random_state']}).")


if __name__ == "__main__":
    main()