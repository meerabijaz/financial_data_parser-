import re
from datetime import datetime
import pandas as pd

class FormatParser:
    def parse_amount(self, value, fmt=None):
        if not isinstance(value, str):
            return None

        clean_value = value.replace(",", "").replace("(", "-").replace(")", "").replace("$", "").replace("€", "").replace("₹", "").replace("-", "").strip()
        multiplier = 1

        if '(' in value or value.endswith('-'):
            multiplier = -1

        try:
            if fmt == 'abbreviated':
                match = re.match(r'\(?(-?\d+(\.\d+)?)([KMB])\)?', value)
                if match:
                    num = float(match.group(1))
                    suffix = match.group(3)
                    factor = {'K': 1e3, 'M': 1e6, 'B': 1e9}.get(suffix.upper(), 1)
                    return {'value': multiplier * num * factor}

            return {'value': multiplier * float(clean_value)}
        except ValueError:
            return None

    def parse_date(self, value):
        if isinstance(value, datetime):
            return value

        try:
            return pd.to_datetime(value, errors='coerce')
        except Exception:
            return None

    def handle_special_formats(self, value):
        if ':' in value:
            try:
                return float(value.split(':')[0])
            except:
                return None
        if '/' in value:
            try:
                num, denom = value.split('/')
                return float(num) / float(denom)
            except:
                return None
        return None
