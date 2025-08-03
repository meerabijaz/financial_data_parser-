import pytest
import pandas as pd
from src.core.type_detector import DataTypeDetector

def test_analyze_column_amounts():
    detector = DataTypeDetector()
    amounts = pd.Series(["$1,234.56", "(2,500.00)", "€1.234,56", "1.5M", "₹1,23,456"])
    dtype, conf, subtype = detector.analyze_column(amounts)
    assert dtype == 'number'
    assert conf >= 0.8

def test_analyze_column_dates():
    detector = DataTypeDetector()
    dates = pd.Series(["12/31/2023", "2023-12-31", "Q4 2023", "Dec-23", "44927"])
    dtype, conf, subtype = detector.analyze_column(dates)
    assert dtype == 'date'
    assert conf >= 0.8

def test_analyze_column_strings():
    detector = DataTypeDetector()
    strings = pd.Series(["Account Name", "Description", "Category", "Company", "Address"])
    dtype, conf, subtype = detector.analyze_column(strings)
    assert dtype == 'string'
    assert conf == 1.0

def test_classify_string_type():
    detector = DataTypeDetector()
    assert detector.classify_string_type(["Main Account"]) == 'account'
    assert detector.classify_string_type(["Transaction Description"]) == 'description'
    assert detector.classify_string_type(["Expense Category"]) == 'category'
    assert detector.classify_string_type(["Acme Corp"]) == 'company'
    assert detector.classify_string_type(["123 Main Street"]) == 'address'
