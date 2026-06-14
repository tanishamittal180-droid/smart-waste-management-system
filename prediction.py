import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

DB_PATH = "data/waste.db"


def predict_fill(bin_id):

    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT fill_percentage
    FROM waste_data
    WHERE bin_id='{bin_id}'
    """

    df = pd.read_sql(query, conn)

    conn.close()

    if len(df) < 5:
        return "Not enough data"

    X = np.arange(len(df)).reshape(-1, 1)

    y = df["fill_percentage"]

    model = LinearRegression()

    model.fit(X, y)

    next_value = model.predict([[len(df)]])

    return round(float(next_value[0]), 2)