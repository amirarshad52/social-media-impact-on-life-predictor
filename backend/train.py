import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline

from .features import DATA, MODEL, TARGET, feature_frame
from .preprocessing import build_preprocessor


def main():
    data = pd.read_csv(DATA)
    x_train, x_test, y_train, y_test = train_test_split(
        feature_frame(data), data[TARGET], test_size=0.2, stratify=data[TARGET], random_state=42,
    )
    candidates = [
        LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
        RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42),
        GradientBoostingClassifier(random_state=42),
    ]
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    best_score = -1
    for estimator in candidates:
        pipeline = make_pipeline(build_preprocessor(), estimator)
        score = cross_val_score(pipeline, x_train, y_train, cv=folds, scoring="f1_macro").mean()
        print(f"{type(estimator).__name__} CV macro F1: {score:.4f}", flush=True)
        if score > best_score:
            best_score, best_pipeline = score, pipeline

    best_pipeline.fit(x_train, y_train)
    predictions = best_pipeline.predict(x_test)
    print(f"Holdout accuracy: {accuracy_score(y_test, predictions):.4f}")
    print(f"Holdout macro F1: {f1_score(y_test, predictions, average='macro'):.4f}")
    MODEL.parent.mkdir(exist_ok=True)
    temp = MODEL.with_suffix(".tmp")
    joblib.dump(best_pipeline, temp)
    temp.replace(MODEL)


if __name__ == "__main__":
    main()
