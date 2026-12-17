import pandas as pd


def assess_csv(file_path):

    df = pd.read_csv(file_path)

    issues = []

    # 1. Completeness: check missing values
    for column in df.columns:

        missing_count = int(df[column].isnull().sum())

        if missing_count > 0:
            issues.append({
                "dimension": "completeness",
                "column_name": column,
                "description": f"{missing_count} missing values found.",
                "affected_rows": missing_count
            })

    # 2. Uniqueness: check duplicate records
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:
        issues.append({
            "dimension": "uniqueness",
            "column_name": "",
            "description": f"{duplicate_count} duplicate records found.",
            "affected_rows": duplicate_count
        })

    # 3. Validity: check email formats
    for column in df.columns:

        if column.lower() == "email":

            invalid_count = int(
                (~df[column].isna() &
                 ~df[column].astype(str).str.match(
                     r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
                 )).sum()
            )

            if invalid_count > 0:
                issues.append({
                    "dimension": "validity",
                    "column_name": column,
                    "description": f"{invalid_count} invalid email addresses found.",
                    "affected_rows": invalid_count
                })

    # 4. Consistency: check extra spaces in text columns
    for column in df.select_dtypes(include=["object", "str"]).columns:

        text_values = df[column].dropna().astype(str)

        inconsistent_count = int(
            (text_values != text_values.str.strip()).sum()
        )

        if inconsistent_count > 0:
            issues.append({
                "dimension": "consistency",
                "column_name": column,
                "description": f"{inconsistent_count} values contain leading or trailing spaces.",
                "affected_rows": inconsistent_count
            })

    # Calculate the quality score
    total_rows = len(df)

    text_columns = df.select_dtypes(include=["object", "str"]).columns

    total_checks = len(df.columns) + 1 + len(text_columns)

    if "email" in [column.lower() for column in df.columns]:
        total_checks += 1

    if total_rows == 0:
        quality_score = 0
    else:
        total_affected = sum(
            issue["affected_rows"] for issue in issues
        )

        maximum_affected = total_rows * total_checks

        quality_score = max(
            0,
            round(100 - (total_affected / maximum_affected * 100), 2)
        )

    summary = {
        "total_rows": total_rows,
        "total_columns": len(df.columns),
        "total_checks": total_checks,
        "total_issues": len(issues)
    }

    return {
        "quality_score": quality_score,
        "total_issues": len(issues),
        "summary": summary,
        "issues": issues
    }