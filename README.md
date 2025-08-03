# Financial Data Parser

A robust financial data parsing system that can process Excel files, intelligently detect data types, handle various formats, and store data in optimized structures for fast retrieval.

## 🚀 Features

### Core Capabilities
- **Excel File Processing**: Support for multiple Excel formats with pandas and openpyxl
- **Intelligent Type Detection**: Automatic detection of data types (string, number, date) with confidence scoring
- **Advanced Format Parsing**: Handle various financial data formats including currencies, percentages, and special notations
- **Optimized Storage**: Multiple storage strategies (pandas, SQLite, dictionary, hybrid) for different use cases
- **Fast Querying**: Efficient querying with range filters, aggregations, and complex criteria
- **Performance Optimization**: Memory-efficient processing with benchmarking capabilities

### Supported Formats

#### Amount Formats
- `$1,234.56` (US currency)
- `€1.234,56` (European format)
- `₹1,23,456.78` (Indian format)
- `(1,234.56)` (Negative in parentheses)
- `1234.56-` (Trailing negative)
- `1.23K, 2.5M, 1.2B` (Abbreviated amounts)
- `15.5%` (Percentages)

#### Date Formats
- `MM/DD/YYYY, DD/MM/YYYY`
- `YYYY-MM-DD, DD-MON-YYYY`
- `Quarter 1 2024, Q1-24`
- `Mar 2024, March 2024`
- Excel serial dates (44927 = Jan 1, 2023)

## 📁 Project Structure

```
financial-data-parser/
├── excel_processor.py          # Main integration class
├── requirements.txt            # Dependencies
├── README.md                  # This file
├── data/
│   ├── sample/                # Sample Excel files
│   └── processed/             # Output directory
├── src/
│   └── core/
│       ├── excel_processor.py # Excel file processing
│       ├── type_detector.py   # Data type detection
│       ├── format_parser.py   # Format parsing
│       └── data_storage.py    # Storage and querying
├── examples/
│   ├── basic_usage.py         # Basic usage examples
│   ├── advanced_parsing.py    # Advanced parsing examples
│   └── performance_demo.py    # Performance benchmarking
└── tests/                     # Unit tests
```

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd financial-data-parser
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python examples/basic_usage.py
   ```

## 📖 Quick Start

### Basic Usage

```python
from excel_processor import FinancialDataParser

# Initialize parser
parser = FinancialDataParser(storage_type='hybrid')

# Process Excel files
file_paths = [
    'data/sample/KH_Bank.XLSX',
    'data/sample/Customer_Ledger_Entries_FULL.xlsx'
]

results = parser.process_files(file_paths, analyze_types=True, parse_formats=True)

# Query data
sample_data = parser.query_data('dataset_name', limit=10)

# Aggregate data
agg_results = parser.aggregate_data(
    'dataset_name',
    group_by=['Account_Type'],
    measures={'Amount_USD': 'sum'}
)
```

### Advanced Usage

```python
# Query with filters
filtered_data = parser.query_data('dataset_name', {
    'Amount_USD': {'min': 1000, 'max': 5000},
    'Account_Type': 'Cash'
})

# Complex aggregation
agg_results = parser.aggregate_data(
    'dataset_name',
    group_by=['Account_Type', 'Transaction_Type'],
    measures={
        'Amount_USD': ['sum', 'mean', 'count'],
        'Amount_EUR': 'sum'
    },
    filters={'Transaction_Date': {'min': '2023-01-01'}}
)
```

## 🔧 Core Components

### 1. ExcelProcessor
Handles Excel file reading and basic information extraction.

```python
from src.core.excel_processor import ExcelProcessor

processor = ExcelProcessor()
processor.load_files(['file.xlsx'])
processor.get_sheet_info()
data = processor.extract_data('file.xlsx', 'Sheet1')
```

### 2. DataTypeDetector
Intelligently detects data types with confidence scoring.

```python
from src.core.type_detector import DataTypeDetector

detector = DataTypeDetector()
data_type, confidence, subtype = detector.analyze_column(column_data)
analysis = detector.get_column_analysis_report(column_data)
```

### 3. FormatParser
Parses various financial data formats.

```python
from src.core.format_parser import FormatParser

parser = FormatParser()
amount = parser.parse_amount('$1,234.56')
date = parser.parse_date('12/31/2023')
special = parser.handle_special_formats('1.5K')
```

### 4. DataStorage
Optimized storage with multiple strategies.

```python
from src.core.data_storage import DataStorage

storage = DataStorage('hybrid')
storage.store_data('dataset_name', dataframe)
results = storage.query_by_criteria('dataset_name', filters)
```

## 📊 Storage Strategies

| Strategy | Use Case | Pros | Cons |
|----------|----------|------|------|
| `pandas` | Small to medium datasets | Fast operations, familiar API | Memory intensive |
| `sqlite` | Large datasets, complex queries | ACID compliance, SQL queries | Slower for simple operations |
| `dict` | Fast lookups, simple queries | Very fast lookups | Limited query capabilities |
| `hybrid` | Balanced performance | Best of both worlds | More complex implementation |

## 🚀 Performance Optimization

### Memory Optimization
- Convert string columns to `category` dtype for large datasets
- Use appropriate storage strategy based on data size
- Monitor memory usage with built-in benchmarking

### Query Optimization
- Use indexes for frequently queried columns
- Leverage range queries for numeric data
- Utilize aggregation for summary statistics

### Processing Optimization
- Use concurrent processing for multiple files
- Implement streaming for very large files
- Cache frequently accessed data

## 📈 Benchmarking

Run performance benchmarks:

```bash
python examples/performance_demo.py
```

This will test:
- Different storage strategies
- Memory usage optimization
- Query performance
- Concurrent processing

## 🧪 Testing

Run the test suite:

```bash
python -m pytest tests/
```

## 📝 Examples

### Basic Usage Example
```bash
python examples/basic_usage.py
```

### Advanced Parsing Example
```bash
python examples/advanced_parsing.py
```

### Performance Demo
```bash
python examples/performance_demo.py
```

## 🔍 API Reference

### FinancialDataParser

#### Methods

- `process_files(file_paths, analyze_types=True, parse_formats=True)`: Process multiple Excel files
- `query_data(dataset_name, filters=None, limit=None)`: Query data with filters
- `aggregate_data(dataset_name, group_by, measures, filters=None)`: Aggregate data
- `get_processing_summary()`: Get comprehensive processing summary
- `export_results(output_dir='data/processed')`: Export results to various formats
- `run_performance_benchmark(dataset_name, query_filters=None)`: Run performance benchmark

### DataTypeDetector

#### Methods

- `analyze_column(data)`: Analyze column and return type with confidence
- `get_column_analysis_report(data)`: Get comprehensive column analysis
- `detect_date_format(sample_values)`: Detect date format in sample values
- `detect_number_format(sample_values)`: Detect number format in sample values

### FormatParser

#### Methods

- `parse_amount(value, detected_format=None)`: Parse financial amounts
- `parse_date(value, detected_format=None)`: Parse dates
- `handle_special_formats(value)`: Handle special formats
- `normalize_currency(value, target_currency='USD')`: Normalize currency values
- `format_amount_for_display(amount_dict, format_type='standard')`: Format for display

### DataStorage

#### Methods

- `store_data(dataset_name, dataframe, column_types=None)`: Store data with indexing
- `query_by_criteria(dataset_name, filters, limit=None)`: Query with criteria
- `aggregate_data(dataset_name, group_by, measures, filters=None)`: Aggregate data
- `get_dataset_info(dataset_name)`: Get dataset information
- `export_data(dataset_name, format_type='csv', **kwargs)`: Export data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the examples directory for usage patterns
- Review the API reference above

## 🔄 Version History

- **v1.0.0**: Initial release with core functionality
- Basic Excel processing
- Type detection
- Format parsing
- Multiple storage strategies
- Performance benchmarking

## 🎯 Roadmap

- [ ] Support for more file formats (CSV, JSON, XML)
- [ ] Real-time data processing
- [ ] Machine learning-based type detection
- [ ] Cloud storage integration
- [ ] Web API interface
- [ ] Advanced visualization capabilities
