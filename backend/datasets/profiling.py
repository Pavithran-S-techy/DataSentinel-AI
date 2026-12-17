import pandas as pd


def profile_csv(file_path):

    df = pd.read_csv(file_path)

    column_profiles = {}

    for column in df.columns:

        data = df[column]

        column_info = {
            "data_type": str(data.dtype),
            "missing_values": int(data.isnull().sum()),
            "unique_values": int(data.nunique()),
            "sample_values": data.dropna().astype(str).head(5).tolist()
        }

        if pd.api.types.is_numeric_dtype(data):

            if data.notna().any():
                column_info["statistics"] = {
                    "minimum": float(data.min()),
                    "maximum": float(data.max()),
                    "mean": float(data.mean()),
                    "median": float(data.median())
                }
            else:
                column_info["statistics"] = None

        column_profiles[column] = column_info

    profile = {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "columns": column_profiles
    }

    return profile