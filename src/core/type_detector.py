import re
import pandas as pd
import numpy as np
from datetime import datetime
from dateutil import parser
import locale

class DataTypeDetector:
    def __init__(self):
        self.date_patterns = [
            r"\d{1,2}/\d{1,2}/\d{2,4}",    # MM/DD/YYYY or DD/MM/YYYY
            r"\d{4}-\d{1,2}-\d{1,2}",      # YYYY-MM-DD
            r"\d{1,2}-\d{1,2}-\d{2,4}",    # DD-MM-YYYY
            r"Q\d\s?\d{2,4}",              # Q4 2023
            r"[A-Za-z]{3,9}[- ]?\d{2,4}",  # Dec-23, March 2024
            r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}",  # 15 Dec 2023
            r"\d{5,}",                     # Excel serial
        ]
        
        self.number_patterns = [
            r"^\(?[\$\€\₹]?\d{1,3}(?:[,\.\d])*[\)]?([MKkBb])?[-]?$",  # $1,234.56, (2,500.00), 1.5M
            r"^[\$\€\₹]?\d{1,3}(?:[,\.\d])*[\)]?([MKkBb])?[-]?$",     # Without parentheses
            r"^[\$\€\₹]?\d{1,3}(?:[,\.\d])*%?$",                       # With percentage
            r"^[\$\€\₹]?\d{1,3}(?:[,\.\d])*\.\d{2}$",                 # Decimal amounts
        ]
        
        self.currency_symbols = ['$', '€', '₹', '£', '¥', '₽', '₩']
        self.abbreviations = {'K': 1000, 'M': 1000000, 'B': 1000000000, 'k': 1000, 'm': 1000000, 'b': 1000000000}

    def analyze_column(self, data):
        """
        Analyzes a column and returns the detected type with confidence score.
        
        Args:
            data (pd.Series): Column data to analyze
            
        Returns:
            tuple: (detected_type, confidence_score, subtype_info)
        """
        # Remove nulls
        clean_data = data.dropna()
        n = len(clean_data)
        
        if n == 0:
            return 'string', 1.0, {'subtype': 'empty'}
        
        # Sample data for analysis (limit to 1000 samples for performance)
        sample_size = min(1000, n)
        sample_data = clean_data.sample(n=sample_size, random_state=42) if n > 1000 else clean_data
        
        # Count matches for each type
        date_count = 0
        number_count = 0
        string_count = 0
        
        for val in sample_data:
            val_str = str(val).strip()
            
            if self._is_date(val_str):
                date_count += 1
            elif self._is_number(val_str):
                number_count += 1
            else:
                string_count += 1
        
        # Calculate confidence scores
        total_samples = len(sample_data)
        date_confidence = date_count / total_samples
        number_confidence = number_count / total_samples
        string_confidence = string_count / total_samples
        
        # Determine primary type
        if date_confidence >= 0.8:
            subtype = self._detect_date_subtype(sample_data)
            return 'date', date_confidence, {'subtype': subtype}
        elif number_confidence >= 0.8:
            subtype = self._detect_number_subtype(sample_data)
            return 'number', number_confidence, {'subtype': subtype}
        else:
            subtype = self.classify_string_type(sample_data)
            return 'string', string_confidence, {'subtype': subtype}

    def _is_date(self, value):
        """Enhanced date detection with multiple formats."""
        # Skip simple numbers that could be mistaken for dates
        # Only skip if it's a pure number without any separators
        if value.replace('.', '').isdigit() and '-' not in value and '/' not in value:
            return False
            
        try:
            # Try Excel serial number first
            if value.isdigit() and 20000 < int(value) < 90000:
                return True
            
            # Try regex patterns first (more specific)
            for pattern in self.date_patterns:
                if re.fullmatch(pattern, value):
                    return True
            
            # Try standard date parsing as fallback
            parser.parse(value)
            return True
        except:
            pass
        return False

    def _is_number(self, value):
        """Enhanced number detection with currency and formatting."""
        # Remove common formatting
        clean_value = value.replace(' ', '').replace(',', '')
        
        # Check for currency symbols
        has_currency = any(symbol in clean_value for symbol in self.currency_symbols)
        
        # Check for abbreviations
        has_abbreviation = any(abbr in clean_value.upper() for abbr in self.abbreviations.keys())
        
        # Try regex patterns
        for pattern in self.number_patterns:
            if re.fullmatch(pattern, clean_value):
                return True
        
        # Try direct numeric conversion
        try:
            # Handle negative numbers in parentheses
            if clean_value.startswith('(') and clean_value.endswith(')'):
                clean_value = '-' + clean_value[1:-1]
            
            # Remove currency symbols and abbreviations for conversion
            for symbol in self.currency_symbols:
                clean_value = clean_value.replace(symbol, '')
            
            for abbr in self.abbreviations.keys():
                if abbr.upper() in clean_value.upper():
                    clean_value = clean_value.upper().replace(abbr.upper(), '')
                    break
            
            # Simple numeric check
            if clean_value.replace('.', '').replace('-', '').isdigit():
                return True
            
            float(clean_value)
            return True
        except:
            pass
        
        return False

    def _detect_date_subtype(self, sample_values):
        """Detects specific date format subtypes."""
        formats = {
            'excel_serial': 0,
            'standard_date': 0,
            'quarter_format': 0,
            'month_year': 0
        }
        
        for val in sample_values:
            val_str = str(val).strip()
            
            if val_str.isdigit() and 20000 < int(val_str) < 90000:
                formats['excel_serial'] += 1
            elif 'Q' in val_str.upper():
                formats['quarter_format'] += 1
            elif re.search(r'[A-Za-z]{3,9}', val_str):
                formats['month_year'] += 1
            else:
                formats['standard_date'] += 1
        
        # Return most common format
        return max(formats, key=formats.get)

    def _detect_number_subtype(self, sample_values):
        """Detects specific number format subtypes."""
        subtypes = {
            'currency': 0,
            'percentage': 0,
            'decimal': 0,
            'integer': 0,
            'abbreviated': 0
        }
        
        for val in sample_values:
            val_str = str(val).strip()
            
            if any(symbol in val_str for symbol in self.currency_symbols):
                subtypes['currency'] += 1
            elif '%' in val_str:
                subtypes['percentage'] += 1
            elif any(abbr in val_str.upper() for abbr in self.abbreviations.keys()):
                subtypes['abbreviated'] += 1
            elif '.' in val_str:
                subtypes['decimal'] += 1
            else:
                subtypes['integer'] += 1
        
        return max(subtypes, key=subtypes.get)

    def classify_string_type(self, sample_values):
        """
        Enhanced string classification with financial domain knowledge.
        """
        keywords = {
            'account': ['account', 'acc', 'ledger', 'gl', 'general ledger'],
            'description': ['desc', 'description', 'details', 'note', 'memo', 'reference'],
            'category': ['category', 'type', 'class', 'group', 'classification'],
            'company': ['company', 'corp', 'inc', 'ltd', 'llc', 'business', 'vendor'],
            'address': ['address', 'street', 'city', 'zip', 'postal', 'location'],
            'transaction': ['transaction', 'txn', 'entry', 'posting', 'journal'],
            'department': ['dept', 'department', 'division', 'unit', 'branch'],
            'project': ['project', 'job', 'contract', 'engagement'],
            'currency': ['currency', 'curr', 'ccy', 'exchange'],
            'status': ['status', 'state', 'condition', 'flag']
        }
        
        scores = {k: 0 for k in keywords.keys()}
        
        for val in sample_values:
            val_lower = str(val).lower()
            for category, words in keywords.items():
                if any(word in val_lower for word in words):
                    scores[category] += 1
        
        # Return category with highest score, or 'string' if no clear match
        max_score = max(scores.values())
        if max_score > 0:
            return max(scores, key=scores.get)
        return 'string'

    def detect_date_format(self, sample_values):
        """Legacy method for backward compatibility."""
        for val in sample_values:
            if self._is_date(str(val)):
                return True
        return False

    def detect_number_format(self, sample_values):
        """Legacy method for backward compatibility."""
        for val in sample_values:
            if self._is_number(str(val)):
                return True
        return False

    def get_column_analysis_report(self, data):
        """
        Generates a comprehensive analysis report for a column.
        
        Args:
            data (pd.Series): Column data to analyze
            
        Returns:
            dict: Comprehensive analysis report
        """
        data_type, confidence, subtype_info = self.analyze_column(data)
        
        report = {
            'detected_type': data_type,
            'confidence': confidence,
            'subtype': subtype_info.get('subtype', 'unknown'),
            'total_rows': len(data),
            'non_null_rows': len(data.dropna()),
            'null_percentage': (len(data) - len(data.dropna())) / len(data) * 100,
            'unique_values': data.nunique(),
            'sample_values': data.dropna().head(5).tolist()
        }
        
        # Add type-specific analysis
        if data_type == 'number':
            numeric_data = pd.to_numeric(data.dropna(), errors='coerce')
            report.update({
                'min_value': numeric_data.min(),
                'max_value': numeric_data.max(),
                'mean_value': numeric_data.mean(),
                'std_dev': numeric_data.std()
            })
        elif data_type == 'date':
            # Try to parse dates for analysis
            try:
                date_data = pd.to_datetime(data.dropna(), errors='coerce')
                report.update({
                    'date_range': {
                        'min': date_data.min(),
                        'max': date_data.max()
                    }
                })
            except:
                pass
        
        return report
      