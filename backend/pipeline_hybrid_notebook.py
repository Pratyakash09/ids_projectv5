# pipeline_hybrid_flask.py
import os
import joblib
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, RobustScaler
from sklearn.model_selection import RandomizedSearchCV
from sklearn.metrics import make_scorer, f1_score
from sklearn.ensemble import IsolationForest
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from xgboost import XGBClassifier
from scipy.stats import randint, uniform

RND = 42

# ---------- Helper: attack mapping ----------
attack_category = {
    'normal': 'Normal',
    'neptune': 'DoS', 'smurf': 'DoS', 'teardrop': 'DoS', 'back': 'DoS', 'pod': 'DoS', 'land': 'DoS',
    'satan': 'Probe', 'ipsweep': 'Probe', 'nmap': 'Probe', 'portsweep': 'Probe',
    'guess_passwd': 'R2L', 'ftp_write': 'R2L', 'imap': 'R2L', 'multihop': 'R2L',
    'phf': 'R2L', 'warezclient': 'R2L', 'warezmaster': 'R2L', 'spy': 'R2L',
    'buffer_overflow': 'U2R', 'rootkit': 'U2R', 'loadmodule': 'U2R', 'perl': 'U2R'
}
category_encoding = {"Normal": 0, "DoS": 1, "Probe": 2, "R2L": 3, "U2R": 4, "Unknown": -1}

# ==============================
# 1) Load CSVs
# ==============================
def load_data(train_csv, test_csv):
    train_df = pd.read_csv(train_csv)
    test_df  = pd.read_csv(test_csv)
    return train_df, test_df

# ==============================
# 2) Assign columns & remove difficulty
# ==============================
def assign_columns(df):
    columns = [
        "duration","protocol_type","service","flag","src_bytes","dst_bytes","land",
        "wrong_fragment","urgent","hot","num_failed_logins","logged_in","num_compromised",
        "root_shell","su_attempted","num_root","num_file_creations","num_shells",
        "num_access_files","num_outbound_cmds","is_host_login","is_guest_login","count",
        "srv_count","serror_rate","srv_serror_rate","rerror_rate","srv_rerror_rate",
        "same_srv_rate","diff_srv_rate","srv_diff_host_rate","dst_host_count",
        "dst_host_srv_count","dst_host_same_srv_rate","dst_host_diff_srv_rate",
        "dst_host_same_src_port_rate","dst_host_srv_diff_host_rate","dst_host_serror_rate",
        "dst_host_srv_serror_rate","dst_host_rerror_rate","dst_host_srv_rerror_rate",
        "label","difficulty"
    ]
    df.columns = columns
    df.drop(columns=["difficulty"], inplace=True)
    return df

# ==============================
# 3) Add attack categories
# ==============================
def add_attack_category(train_df, test_df):
    train_df['attack_category'] = train_df['label'].map(lambda x: attack_category.get(x, 'Unknown'))
    test_df['attack_category']  = test_df['label'].map(lambda x: attack_category.get(x, 'Unknown'))
    train_df['attack_category_encoded'] = train_df['attack_category'].map(category_encoding)
    test_df['attack_category_encoded']  = test_df['attack_category'].map(category_encoding)
    return train_df, test_df

# ==============================
# 4) Encode categoricals
# ==============================
def encode_categoricals(train_df, test_df):
    le = LabelEncoder()
    le.fit(pd.concat([train_df['service'], test_df['service']], axis=0))
    train_df['service'] = le.transform(train_df['service'])
    test_df['service']  = le.transform(test_df['service'])

    all_df = pd.concat([train_df, test_df], axis=0)
    all_df = pd.get_dummies(all_df, columns=['protocol_type', 'flag'])

    train_processed = all_df.iloc[:len(train_df)].copy()
    test_processed  = all_df.iloc[len(train_df):].copy()

    for c in ['label', 'attack_category']:
        if c in train_processed.columns:
            train_processed.drop(columns=[c], inplace=True)
            test_processed.drop(columns=[c], inplace=True)

    encoded_columns = [c for c in train_processed.columns if c != 'attack_category_encoded']
    return train_processed, test_processed, le, encoded_columns

# ==============================
# 5) Scale numeric
# ==============================
def scale_numeric(train_processed, test_processed):
    numeric_cols = train_processed.select_dtypes(include=['int64','float64']).columns.tolist()
    numeric_cols.remove('attack_category_encoded')

    scaler = RobustScaler()
    train_processed[numeric_cols] = scaler.fit_transform(train_processed[numeric_cols])
    test_processed[numeric_cols]  = scaler.transform(test_processed[numeric_cols])

    return train_processed, test_processed, scaler, numeric_cols

# ==============================
# 6) Drop highly correlated
# ==============================
def drop_high_corr(X, threshold=0.9):
    corr = X.corr().abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    to_drop = [col for col in upper.columns if any(upper[col] > threshold)]
    return to_drop

# ==============================
# 7) Train XGBoost
# ==============================
def train_with_cv(X, y):
    xgb_pipe = ImbPipeline([
        ('smote', SMOTE(random_state=RND)),
        ('clf', XGBClassifier(objective='multi:softprob', eval_metric='mlogloss',
                              random_state=RND, n_jobs=-1))
    ])
    param_dist = {
        'clf__n_estimators': randint(100, 400),
        'clf__max_depth': randint(3, 8),
        'clf__learning_rate': uniform(0.01, 0.2),
        'clf__subsample': uniform(0.6, 0.4),
        'clf__colsample_bytree': uniform(0.6, 0.4),
    }
    scorer = make_scorer(f1_score, average='macro')
    rand_search = RandomizedSearchCV(
        xgb_pipe, param_distributions=param_dist, n_iter=20,
        scoring=scorer, cv=3, n_jobs=-1, random_state=RND, verbose=1
    )
    rand_search.fit(X, y)
    return rand_search

# ==============================
# 8) Train Isolation Forest
# ==============================
def train_isolation_forest(X):
    iso = IsolationForest(contamination=0.01, random_state=RND)
    iso.fit(X)
    return iso

# ==============================
# 9) Flask-compatible pipeline
# ==============================
def run_hybrid_pipeline_flask(train_csv, test_csv, out_dir="artifacts"):
    os.makedirs(out_dir, exist_ok=True)

    train_df, test_df = load_data(train_csv, test_csv)
    train_df, test_df = assign_columns(train_df), assign_columns(test_df)
    train_df, test_df = add_attack_category(train_df, test_df)

    train_scaled, test_scaled, le_service, encoded_columns = encode_categoricals(train_df, test_df)
    train_scaled, test_scaled, scaler, numeric_cols = scale_numeric(train_scaled, test_scaled)

    # Split X/y
    X = train_scaled.drop('attack_category_encoded', axis=1)
    y = train_scaled['attack_category_encoded']

    # Drop correlated
    to_drop = drop_high_corr(X)
    X_reduced = X.drop(columns=to_drop)
    test_reduced = test_scaled.drop(columns=to_drop + ['attack_category_encoded'], errors='ignore')

    # Columns used by XGBoost
    xgb_columns = X_reduced.columns.tolist()
    
    # Train models
    best_xgb = train_with_cv(X_reduced, y)
    X_normal = X_reduced[y == 0]
    iso_forest = train_isolation_forest(X_normal)
    iso_columns = X_normal.columns.tolist()

    # Save artifacts
    joblib.dump(le_service, os.path.join(out_dir, "le_service.pkl"))
    joblib.dump(scaler, os.path.join(out_dir, "scaler.pkl"))
    joblib.dump(best_xgb, os.path.join(out_dir, "xgb_best_pipeline.pkl"))
    joblib.dump(iso_forest, os.path.join(out_dir, "isolation_forest.pkl"))

    pd.DataFrame({"feature": to_drop}).to_csv(os.path.join(out_dir, "dropped_features.csv"), index=False)
    pd.DataFrame({"xgb_columns": xgb_columns}).to_csv(os.path.join(out_dir, "xgb_columns.csv"), index=False)
    pd.DataFrame({"iso_columns": iso_columns}).to_csv(os.path.join(out_dir, "iso_columns.csv"), index=False)
    pd.DataFrame({"numeric_columns": numeric_cols}).to_csv(os.path.join(out_dir, "numeric_columns.csv"), index=False)
    pd.DataFrame({"encoded_columns": encoded_columns}).to_csv(os.path.join(out_dir, "encoded_columns.csv"), index=False)

    X_reduced.to_csv(os.path.join(out_dir, "train_preprocessed.csv"), index=False)
    test_reduced.to_csv(os.path.join(out_dir, "test_preprocessed.csv"), index=False)

    # Return summary for Flask
    return {
        "le_service": "le_service.pkl",
        "scaler": "scaler.pkl",
        "xgb_model": "xgb_best_pipeline.pkl",
        "isolation_forest": "isolation_forest.pkl",
        "dropped_features": "dropped_features.csv",
        "xgb_columns": "xgb_columns.csv",
        "iso_columns": "iso_columns.csv",
        "numeric_columns": "numeric_columns.csv",
        "encoded_columns": "encoded_columns.csv",
        "train_preprocessed": "train_preprocessed.csv",
        "test_preprocessed": "test_preprocessed.csv",
        "num_train_rows": X_reduced.shape[0],
        "num_test_rows": test_reduced.shape[0],
        "logs": ["Pipeline executed successfully and artifacts saved"]
    }

if __name__ == "__main__":
    train_csv = "data/train.csv"
    test_csv = "data/test.csv"
    output = run_hybrid_pipeline_flask(train_csv, test_csv)
    print(output)
