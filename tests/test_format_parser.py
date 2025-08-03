import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.format_parser import FormatParser
import pytest

@pytest.fixture
def parser():
    return FormatParser()

def test_parse_usd_amount(parser):
    result = parser.parse_amount("$1,234.56")
    assert result['value'] == 1234.56
    assert result['currency'] == 'USD'

def test_parse_eur_amount(parser):
    result = parser.parse_amount("€1.234,56")
    assert abs(result['value'] - 1234.56) < 0.01
    assert result['currency'] == 'EUR'

def test_parse_inr_amount(parser):
    result = parser.parse_amount("₹1,23,456")
    assert result['value'] == 123456
    assert result['currency'] == 'INR'

def test_parse_negative_parentheses(parser):
    result = parser.parse_amount("(2,500.00)")
    assert result['value'] == -2500.00

def test_parse_trailing_negative(parser):
    result = parser.parse_amount("1234.56-")
    assert result['value'] == -1234.56

def test_parse_abbreviated_amount(parser):
    result = parser.parse_amount("1.5M")
    assert result['value'] == 1500000

def test_parse_date_mmddyyyy(parser):
    result = parser.parse_date("12/31/2023")
    assert result['value'].year == 2023
    assert result['value'].month == 12
    assert result['value'].day == 31

def test_parse_date_excel_serial(parser):
    result = parser.parse_date("44927")
    assert result['format'] == 'excel_serial'
    assert result['value'].year == 2023

def test_parse_date_quarter(parser):
    result = parser.parse_date("Q4 2023")
    assert result['format'] == 'quarter'
    assert result['value'].month == 10
    assert result['value'].year == 2023
