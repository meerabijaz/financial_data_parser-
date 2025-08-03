import os
import pytest
import pandas as pd
from src.core.excel_processor import ExcelProcessor

# Path to sample Excel files in your test_data directory
SAMPLE_FILE = os.path.join("tests", "test_data", "KH_Bank.xlsx")

@pytest.fixture
def processor():
    return ExcelProcessor()

def test_load_files_and_sheet_info(processor):
    processor.load_files([SAMPLE_FILE])
    
    assert SAMPLE_FILE in processor.sheets_info
    assert isinstance(processor.sheets_info[SAMPLE_FILE], list)
    assert len(processor.sheets_info[SAMPLE_FILE]) > 0
    
    # Also test backward-compatible `sheets` field
    assert SAMPLE_FILE in processor.sheets
    assert processor.sheets[SAMPLE_FILE] == processor.sheets_info[SAMPLE_FILE]

def test_extract_data(processor):
    processor.load_files([SAMPLE_FILE])
    sheet_name = processor.sheets[SAMPLE_FILE][0]  # Get first sheet name
    df = processor.extract_data(SAMPLE_FILE, sheet_name)
    
    assert df is not None
    assert isinstance(df, pd.DataFrame)
    assert not df.empty

def test_preview_data(capsys, processor):
    processor.load_files([SAMPLE_FILE])
    sheet_name = processor.sheets[SAMPLE_FILE][0]
    processor.preview_data(SAMPLE_FILE, sheet_name, rows=2)

    captured = capsys.readouterr()
    assert "Preview of" in captured.out
    assert sheet_name in captured.out
