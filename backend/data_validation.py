# # data_validation.py
# import os
# import pandas as pd
# import difflib
# import joblib

# # ==============================
# # CONFIG
# # ==============================
# data_dir = "data"               # folder containing raw datasets
# validated_dir = "data_validated" # folder for validated datasets
# artifacts_dir = "artifacts"     # folder with saved scaler, encoders, etc.

# os.makedirs(validated_dir, exist_ok=True)

# # Expected schema
# expected_columns = [
#     "duration","protocol_type","service","flag","src_bytes","dst_bytes","land",
#     "wrong_fragment","urgent","hot","num_failed_logins","logged_in","num_compromised",
#     "root_shell","su_attempted","num_root","num_file_creations","num_shells",
#     "num_access_files","num_outbound_cmds","is_host_login","is_guest_login","count",
#     "srv_count","serror_rate","srv_serror_rate","rerror_rate","srv_rerror_rate",
#     "same_srv_rate","diff_srv_rate","srv_diff_host_rate","dst_host_count",
#     "dst_host_srv_count","dst_host_same_srv_rate","dst_host_diff_srv_rate",
#     "dst_host_same_src_port_rate","dst_host_srv_diff_host_rate","dst_host_serror_rate",
#     "dst_host_srv_serror_rate","dst_host_rerror_rate","dst_host_srv_rerror_rate",
#     "label","difficulty"
# ]

# numeric_cols = [
#     "duration","src_bytes","dst_bytes","land","wrong_fragment","urgent","hot",
#     "num_failed_logins","logged_in","num_compromised","root_shell","su_attempted",
#     "num_root","num_file_creations","num_shells","num_access_files","num_outbound_cmds",
#     "is_host_login","is_guest_login","count","srv_count","serror_rate","srv_serror_rate",
#     "rerror_rate","srv_rerror_rate","same_srv_rate","diff_srv_rate","srv_diff_host_rate",
#     "dst_host_count","dst_host_srv_count","dst_host_same_srv_rate","dst_host_diff_srv_rate",
#     "dst_host_same_src_port_rate","dst_host_srv_diff_host_rate","dst_host_serror_rate",
#     "dst_host_srv_serror_rate","dst_host_rerror_rate","dst_host_srv_rerror_rate"
# ]
# categorical_cols = ["protocol_type","service","flag","label","difficulty"]

# # ==============================
# # DATA VALIDATION FUNCTION
# # ==============================
# def validate_dataset(file_path, save_dir=validated_dir):
#     """
#     Validates a dataset CSV:
#     - Renames columns to match expected
#     - Adds missing columns with default values
#     - Removes extra columns
#     - Enforces correct data types
#     - Ensures scaler-required features exist
#     Returns a dictionary suitable for Flask JSON response
#     """
#     df = pd.read_csv(file_path)
#     logs = []

#     # Helper: find closest column names
#     def find_closest_column(col, expected_cols):
#         matches = difflib.get_close_matches(col, expected_cols, n=1, cutoff=0.6)
#         return matches[0] if matches else None

#     # 1️⃣ Rename columns to closest match
#     rename_mapping = {}
#     for col in df.columns:
#         closest = find_closest_column(col, expected_columns)
#         if closest and col != closest:
#             rename_mapping[col] = closest
#     df.rename(columns=rename_mapping, inplace=True)
#     if rename_mapping:
#         logs.append(f"Renamed columns: {rename_mapping}")

#     # 2️⃣ Add missing columns with default values
#     missing_cols_added = []
#     for col in expected_columns:
#         if col not in df.columns:
#             default_value = 0 if col in numeric_cols else 'Unknown'
#             df[col] = default_value
#             missing_cols_added.append(col)
#             logs.append(f"Added missing column: {col} with default {default_value}")

#     # 3️⃣ Remove extra columns
#     extra_cols = [col for col in df.columns if col not in expected_columns]
#     if extra_cols:
#         df.drop(columns=extra_cols, inplace=True)
#         logs.append(f"Removed extra columns: {extra_cols}")

#     # 4️⃣ Enforce correct data types
#     for col in numeric_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
#     for col in categorical_cols:
#         if col in df.columns:
#             df[col] = df[col].astype(str).fillna('Unknown')

#     # 5️⃣ Ensure all scaler features exist
#     scaler_path = os.path.join("artifacts", "scaler.pkl")
#     if os.path.exists(scaler_path):
#         scaler = joblib.load(scaler_path)
#         scaler_features = scaler.feature_names_in_
#         for col in scaler_features:
#             if col not in df.columns:
#                 df[col] = 0
#                 logs.append(f"Added missing scaler-required column: {col}")
#         df = df[list(scaler_features) + [c for c in df.columns if c not in scaler_features]]

#     # 6️⃣ Save validated dataset
#     filename = os.path.basename(file_path)
#     validated_file = os.path.join(save_dir, f"validated_{filename}")
#     df.to_csv(validated_file, index=False)
#     logs.append(f"Validated dataset saved: {validated_file}")

#     return {
#         "validated_file_path": validated_file,
#         "missing_columns_added": missing_cols_added,
#         "extra_columns_removed": extra_cols,
#         "rows": df.shape[0],
#         "columns": df.shape[1],
#         "logs": logs
#     }

# # Optional standalone run
# if __name__ == "__main__":
#     dataset_name = "kddcup99_csv.csv"
#     file_path = os.path.join(data_dir, dataset_name)
#     result = validate_dataset(file_path)
#     print(result)



import os
import pandas as pd
import difflib
import joblib

# ==============================
# CONFIG
# ==============================
validated_dir = "data_validated" 
os.makedirs(validated_dir, exist_ok=True)

# Expected schema
expected_columns = [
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
numeric_cols = [col for col in expected_columns if col not in ["protocol_type", "service", "flag", "label", "difficulty"]]
categorical_cols = ["protocol_type","service","flag","label","difficulty"]

# ==============================
# DATA VALIDATION FUNCTION
# ==============================
def validate_dataset(file_path, save_dir=validated_dir):
    """
    Validates a dataset CSV and returns a dictionary for the Flask response.
    """
    try:
        # FIX: Added low_memory=False to resolve DtypeWarning
        df = pd.read_csv(file_path, low_memory=False)
        logs = [f"Successfully loaded {os.path.basename(file_path)}."]
    except Exception as e:
        return {"error": f"Could not read the CSV file: {e}"}


    # Helper to find closest column names
    def find_closest_column(col, expected_cols):
        matches = difflib.get_close_matches(col, expected_cols, n=1, cutoff=0.6)
        return matches[0] if matches else None

    # 1. Rename columns to closest match
    rename_mapping = {col: find_closest_column(col, expected_columns) for col in df.columns if find_closest_column(col, expected_columns) and col != find_closest_column(col, expected_columns)}
    if rename_mapping:
        df.rename(columns=rename_mapping, inplace=True)
        logs.append(f"Renamed columns: {rename_mapping}")

    # 2. Add missing columns with default values
    missing_cols_added = []
    for col in expected_columns:
        if col not in df.columns:
            default_value = 0 if col in numeric_cols else 'Unknown'
            df[col] = default_value
            missing_cols_added.append(col)
    if missing_cols_added:
        logs.append(f"Added missing columns: {missing_cols_added}")
    
    # 3. Remove extra columns
    extra_cols = [col for col in df.columns if col not in expected_columns]
    if extra_cols:
        df.drop(columns=extra_cols, inplace=True)
        logs.append(f"Removed extra columns: {extra_cols}")

    # 4. Enforce correct data types
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    for col in categorical_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).fillna('Unknown')
    logs.append("Enforced correct data types for all expected columns.")

    # 5. Save validated dataset
    filename = os.path.basename(file_path)
    validated_file = os.path.join(save_dir, f"validated_{filename}")
    df.to_csv(validated_file, index=False)
    logs.append(f"Validated dataset saved: {validated_file}")

    return {
        "validated_file_path": validated_file,
        "missing_columns_added": missing_cols_added,
        "extra_columns_removed": extra_cols,
        "rows": df.shape[0],
        "columns": df.shape[1],
        "logs": logs
    }