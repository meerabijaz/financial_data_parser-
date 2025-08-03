import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.excel_processor import ExcelProcessor

@pytest.fixture
def processor():
    return ExcelProcessor()

def test_load_files_and_sheet_info(processor):
    # Use sample files if available, else skip
    sample_files = [
        'data/sample/KH_Bank.XLSX',
        'data/sample/Customer_Ledger_Entries_FULL.xlsx'
    ]
    existing_files = [f for f in sample_files if os.path.exists(f)]
    if not existing_files:
        pytest.skip("Sample Excel files not found.")
    
    processor.load_files(existing_files)
    for f in existing_files:
        assert f in processor.files
        assert isinstance(processor.sheets_info[f], list)
        assert len(processor.sheets_info[f]) > 0

def test_extract_data(processor):
    sample_file = 'data/sample/KH_Bank.XLSX'
    if not os.path.exists(sample_file):
        pytest.skip("Sample Excel file not found.")
    
    processor.load_files([sample_file])
    sheet_name = processor.sheets_info[sample_file][0]
    df = processor.extract_data(sample_file, sheet_name)
    assert df is not None
    assert hasattr(df, 'columns')
