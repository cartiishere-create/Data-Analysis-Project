
import pandas as pd
from io import BytesIO
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder


def encode_columns(df, columns, method):
    result = df.copy()

    for col in columns:
        if method == "One-Hot Encoding":
            result = pd.get_dummies(
                result,
                columns=[col],
                dtype=int
            )

        elif method == "Label Encoding":
            encoder = LabelEncoder()
            result[col] = encoder.fit_transform(
                result[col].fillna("Missing").astype(str)
            )

    return result


def scale_columns(df, columns, method):
    result = df.copy()

    if method == "StandardScaler":
        scaler = StandardScaler()
    else:
        scaler = MinMaxScaler()

    if columns:
        result[columns] = scaler.fit_transform(result[columns])

    return result


def to_csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def to_excel_bytes(df):
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)

    return output.getvalue()
