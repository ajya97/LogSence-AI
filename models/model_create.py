import numpy as np
import pandas as pd
import joblib
try:
    from sklearn.ensemble import (
        HistGradientBoostingClassifier,
        RandomForestClassifier,
    )
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, classification_report
    from sklearn.model_selection import train_test_split
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
except ImportError:
    print("scikit-learn not installed. Run: pip install scikit-learn")
def benchmark_models(feature_df,y) -> None:
    """Multi-class train/test benchmark using scikit-learn (target: 85%–90%)."""

    X_train, X_test, y_train, y_test = train_test_split(
        feature_df, y, test_size=0.2, random_state=42, stratify=y
    )

    models = {
        "LogisticRegression (Linear Baseline)": Pipeline(
            [("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000))]
        ),
        "RandomForestClassifier": RandomForestClassifier(
            n_estimators=250, max_depth=18, random_state=42, n_jobs=-1
        ),
        "HistGradientBoostingClassifier": HistGradientBoostingClassifier(
            max_iter=250, learning_rate=0.07, max_depth=7, random_state=42
        ),
        "MLPClassifier (Neural Net)": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    MLPClassifier(
                        hidden_layer_sizes=(128, 64),
                        max_iter=80,
                        random_state=42,
                    ),
                ),
            ]
        ),
    }

    best_model,best_acc = "",float('-inf')    
    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        if not best_model:
            best_model = model
            best_acc = acc
        elif best_acc < acc:
            best_model = model
            best_acc = acc

    return best_model.fit(feature_df,y)


df = pd.read_csv('../data/logs/training_logs.csv')
feature_df = pd.get_dummies(
    df.drop(columns=["timestamp", "error_type"]),
    columns=["service", "status_code"],
    drop_first=False,
)
y = df["error_type"]

model = benchmark_models(feature_df,y)
joblib.dump(model, 'best_model/best_model.joblib')

testing_df = pd.read_csv('../data/logs/live_logs.csv')
X = pd.get_dummies(
    testing_df.drop(columns=["timestamp", "error_type"]),
    columns=["service", "status_code"],
    drop_first=False,
)
y = testing_df['error_type']
pred = model.predict(X)
clr = classification_report(y,pred)
with open("classification_report",'w+') as f:
    f.write(clr)