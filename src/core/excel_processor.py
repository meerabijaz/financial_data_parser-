import pandas as pd
import os

class ExcelProcessor:
    def __init__(self):
        self.files = []
        self.sheets_info = {}
        self.sheets = {}  # ✅ Added for test compatibility

    def load_files(self, file_paths):
        self.files = file_paths
        self.sheets_info = {}
        self.sheets = {}  # ✅ Ensure it's reset
        for file in file_paths:
            try:
                xl = pd.ExcelFile(file)
                sheet_names = xl.sheet_names
                self.sheets_info[file] = sheet_names
                self.sheets[file] = sheet_names  # ✅ Match test expectations
            except Exception as e:
                print(f"[Error] Failed to load '{file}': {e}")

    def get_sheet_info(self):
        return self.sheets_info

    def extract_data(self, file_path, sheet_name):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"[Error] File '{file_path}' not found.")
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, engine="openpyxl")
            return df
        except Exception as e:
            print(f"[Error] Failed to extract sheet '{sheet_name}' from '{file_path}': {e}")
            return None

    def preview_data(self, file_path, sheet_name, rows=5):
        df = self.extract_data(file_path, sheet_name)
        if df is not None:
            print(f"📄 Preview of '{sheet_name}' in '{os.path.basename(file_path)}':")
            print(df.head(rows))
        else:
            print("[Error] Data preview failed.")
