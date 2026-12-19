import numpy as np
import pandas as pd

from src import cleaning as c


def test_standardize_columns():
    df = pd.DataFrame(columns=[" Patient ID", "Weight KG"])
    assert list(c.standardize_columns(df).columns) == ["patient_id", "weight_kg"]


def test_gender_standardization():
    df = pd.DataFrame({"gender": ["M", "female", "FEMALE", "x", None]})
    out = c.standardize_gender(df)["gender"].tolist()
    assert out[:3] == ["Male", "Female", "Female"]
    assert pd.isna(out[3]) and pd.isna(out[4])


def test_split_blood_pressure():
    df = pd.DataFrame({"blood_pressure": ["120/80", "N/A"]})
    out = c.split_blood_pressure(df)
    assert out.loc[0, "bp_systolic"] == 120 and out.loc[0, "bp_diastolic"] == 80
    assert np.isnan(out.loc[1, "bp_systolic"])


def test_temperature_fahrenheit_to_celsius():
    df = pd.DataFrame({"temperature": [98.6, 37.0]})
    out = c.fix_temperature_units(df)["temperature"].tolist()
    assert out == [37.0, 37.0]


def test_valid_ranges_remove_outliers():
    df = pd.DataFrame({"age": [30, 200, -1], "heart_rate": [70, 400, 0]})
    out = c.apply_valid_ranges(df)
    assert out["age"].isna().tolist() == [False, True, True]
    assert out["heart_rate"].isna().tolist() == [False, True, True]


def test_remove_duplicates():
    df = pd.DataFrame({"patient_id": ["1", "1", "2"], "admission_date": ["a", "a", "b"]})
    assert len(c.remove_duplicates(df)) == 2


def test_discharge_before_admission_set_missing():
    df = pd.DataFrame({
        "admission_date": pd.to_datetime(["2024-01-10"]),
        "discharge_date": pd.to_datetime(["2024-01-05"]),
    })
    assert c.fix_date_logic(df)["discharge_date"].isna().all()


def test_anonymize_drops_name_and_hashes_id():
    df = pd.DataFrame({"patient_id": ["P1"], "name": ["Arun"]})
    out = c.anonymize(df, salt="s")
    assert "name" not in out.columns and out.loc[0, "patient_id"] != "P1"
