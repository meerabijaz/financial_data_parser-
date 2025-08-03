#!/usr/bin/env python3
"""
Advanced Parsing Example for Financial Data Parser

This example demonstrates advanced format parsing, data transformation,
and complex querying capabilities.
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.excel_processor import FinancialDataParser
from src.core.format_parser import FormatParser
from src.core.type_detector import DataTypeDetector

def advanced_format_parsing():
    """Demonstrate advanced format parsing capabilities."""
    print("="*80)
    print("ADVANCED FORMAT PARSING DEMONSTRATION")
    print("="*80)
    
    parser = FormatParser()
    
    # Complex financial data formats
    complex_formats = {
        'currencies': [
            '$1,234.56',
            '€1.234,56',
            '₹1,23,456.78',
            '£2,500.00',
            '¥100,000',
            '(1,234.56)',  # Negative in parentheses
            '1234.56-',     # Trailing negative
            '€1.234,56-',   # European format with negative
        ],
        'abbreviated': [
            '1.5K',
            '2.3M',
            '1.2B',
            '500K',
            '750M',
            '1.5T',
            '(2.5M)',       # Negative abbreviated
            '1.2B-',        # Trailing negative
        ],
        'percentages': [
            '15.5%',
            '(2.3%)',
            '0.25%',
            '100%',
            '1,234.56%',
            '2.5M%',
        ],
        'ratios': [
            '2.5:1',
            '1.5x',
            '3:2',
            '1:1',
            '10:1',
        ],
        'ranges': [
            '100-200',
            '$1M-$2M',
            '€500K-€750K',
            '50%-75%',
            'Q1-Q4',
        ],
        'fractions': [
            '1/2',
            '3/4',
            '1/3',
            '2/5',
        ]
    }
    
    for format_type, values in complex_formats.items():
        print(f"\n{format_type.upper()} FORMATS:")
        print("-" * 40)
        
        for value in values:
            if format_type in ['currencies', 'abbreviated', 'percentages']:
                parsed = parser.parse_amount(value)
                formatted = parser.format_amount_for_display(parsed, 'currency')
                print(f"  {value:15} -> {parsed['value']:12.2f} ({parsed['format']:12}) -> {formatted}")
            else:
                parsed = parser.handle_special_formats(value)
                print(f"  {value:15} -> {parsed['value']} ({parsed['format']})")

def create_synthetic_financial_data():
    """Create synthetic financial data for testing."""
    print("\n" + "="*80)
    print("CREATING SYNTHETIC FINANCIAL DATA")
    print("="*80)
    
    # Generate synthetic data
    np.random.seed(42)
    n_records = 1000
    
    # Transaction dates
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_records)]
    
    # Account types
    account_types = ['Cash', 'Accounts Receivable', 'Inventory', 'Equipment', 'Accounts Payable']
    
    # Transaction types
    transaction_types = ['Payment', 'Receipt', 'Purchase', 'Sale', 'Transfer', 'Adjustment']
    
    # Generate data
    data = {
        'Transaction_Date': dates,
        'Account_Type': np.random.choice(account_types, n_records),
        'Transaction_Type': np.random.choice(transaction_types, n_records),
        'Description': [f'Transaction {i+1}' for i in range(n_records)],
        'Amount_USD': np.random.normal(1000, 500, n_records),
        'Amount_EUR': np.random.normal(850, 425, n_records),
        'Amount_JPY': np.random.normal(110000, 55000, n_records),
        'Percentage': np.random.uniform(0, 100, n_records),
        'Ratio': np.random.uniform(0.1, 10, n_records),
        'Reference': [f'REF-{i+1:04d}' for i in range(n_records)]
    }
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Format amounts with currency symbols and formatting
    df['Amount_USD_Formatted'] = df['Amount_USD'].apply(lambda x: f"${x:,.2f}")
    df['Amount_EUR_Formatted'] = df['Amount_EUR'].apply(lambda x: f"€{x:,.2f}")
    df['Amount_JPY_Formatted'] = df['Amount_JPY'].apply(lambda x: f"¥{x:,.0f}")
    df['Percentage_Formatted'] = df['Percentage'].apply(lambda x: f"{x:.2f}%")
    
    # Add some negative values
    negative_mask = np.random.choice([True, False], n_records, p=[0.2, 0.8])
    df.loc[negative_mask, 'Amount_USD_Formatted'] = df.loc[negative_mask, 'Amount_USD'].apply(
        lambda x: f"({abs(x):,.2f})"
    )
    
    # Add some abbreviated values
    large_mask = df['Amount_USD'] > 5000
    df.loc[large_mask, 'Amount_USD_Formatted'] = df.loc[large_mask, 'Amount_USD'].apply(
        lambda x: f"${x/1000:.1f}K" if x < 1000000 else f"${x/1000000:.1f}M"
    )
    
    return df

def advanced_data_analysis():
    """Demonstrate advanced data analysis capabilities."""
    print("\n" + "="*80)
    print("ADVANCED DATA ANALYSIS")
    print("="*80)
    
    # Create synthetic data
    df = create_synthetic_financial_data()
    
    # Initialize parser
    parser = FinancialDataParser(storage_type='hybrid')
    
    # Store the synthetic data
    parser.storage.store_data('synthetic_financial', df)
    
    # Analyze column types
    detector = DataTypeDetector()
    format_parser = FormatParser()
    
    print("\nColumn Type Analysis:")
    print("-" * 50)
    
    for column in df.columns:
        analysis = detector.get_column_analysis_report(df[column])
        print(f"\n{column}:")
        print(f"  Type: {analysis['detected_type']} (confidence: {analysis['confidence']:.2f})")
        print(f"  Subtype: {analysis['subtype']}")
        print(f"  Non-null: {analysis['non_null_rows']}/{analysis['total_rows']}")
        
        if analysis['detected_type'] == 'number':
            print(f"  Range: {analysis['min_value']:.2f} to {analysis['max_value']:.2f}")
            print(f"  Mean: {analysis['mean_value']:.2f}")
    
    # Parse formatted amounts
    print("\nFormat Parsing Analysis:")
    print("-" * 50)
    
    formatted_columns = [col for col in df.columns if 'Formatted' in col]
    
    for column in formatted_columns:
        print(f"\n{column}:")
        sample_values = df[column].head(5).tolist()
        
        for value in sample_values:
            if 'Amount' in column:
                parsed = format_parser.parse_amount(value)
                print(f"  {value} -> {parsed['value']} ({parsed['format']})")
            elif 'Percentage' in column:
                parsed = format_parser.parse_amount(value)
                print(f"  {value} -> {parsed['value']} ({parsed['format']})")
    
    # Advanced queries
    print("\nAdvanced Query Examples:")
    print("-" * 50)
    
    # Query by date range
    date_range_query = {
        'Transaction_Date': {
            'min': datetime(2023, 6, 1),
            'max': datetime(2023, 6, 30)
        }
    }
    
    june_data = parser.query_data('synthetic_financial', date_range_query)
    print(f"June 2023 transactions: {len(june_data)} records")
    
    # Query by amount range
    amount_query = {
        'Amount_USD': {
            'min': 1000,
            'max': 2000
        }
    }
    
    medium_amounts = parser.query_data('synthetic_financial', amount_query)
    print(f"Medium amount transactions ($1K-$2K): {len(medium_amounts)} records")
    
    # Query by account type
    account_query = {'Account_Type': 'Cash'}
    cash_transactions = parser.query_data('synthetic_financial', account_query)
    print(f"Cash transactions: {len(cash_transactions)} records")
    
    # Complex aggregation
    print("\nComplex Aggregation:")
    print("-" * 50)
    
    # Aggregate by account type and transaction type
    agg_results = parser.aggregate_data(
        'synthetic_financial',
        group_by=['Account_Type', 'Transaction_Type'],
        measures={
            'Amount_USD': ['sum', 'mean', 'count'],
            'Percentage': 'mean'
        }
    )
    
    print("Aggregation by Account Type and Transaction Type:")
    print(agg_results.head(10))
    
    # Time-based aggregation
    df_with_dates = parser.storage.data['synthetic_financial'].copy()
    df_with_dates['Month'] = pd.to_datetime(df_with_dates['Transaction_Date']).dt.to_period('M')
    
    # Store the enhanced data
    parser.storage.store_data('synthetic_financial_monthly', df_with_dates)
    
    monthly_agg = parser.aggregate_data(
        'synthetic_financial_monthly',
        group_by=['Month'],
        measures={
            'Amount_USD': ['sum', 'mean'],
            'Amount_EUR': 'sum',
            'Amount_JPY': 'sum'
        }
    )
    
    print("\nMonthly Aggregation:")
    print(monthly_agg.head())

def demonstrate_error_handling():
    """Demonstrate error handling and data validation."""
    print("\n" + "="*80)
    print("ERROR HANDLING AND DATA VALIDATION")
    print("="*80)
    
    format_parser = FormatParser()
    
    # Test error cases
    error_cases = [
        '',                    # Empty string
        'invalid',             # Invalid number
        '12/32/2023',         # Invalid date
        'abc123',             # Mixed string/number
        '1,2,3,4',            # Multiple commas
        '1.2.3.4',            # Multiple decimals
        'Q5 2023',            # Invalid quarter
        '13/13/2023',         # Invalid month/day
    ]
    
    print("\nError Handling Examples:")
    print("-" * 40)
    
    for case in error_cases:
        # Test amount parsing
        amount_result = format_parser.parse_amount(case)
        print(f"Amount '{case}': {amount_result['format']} - {amount_result.get('error', 'OK')}")
        
        # Test date parsing
        date_result = format_parser.parse_date(case)
        print(f"Date   '{case}': {date_result['format']} - {date_result.get('error', 'OK')}")
        print()

def demonstrate_performance_optimization():
    """Demonstrate performance optimization techniques."""
    print("\n" + "="*80)
    print("PERFORMANCE OPTIMIZATION")
    print("="*80)
    
    # Test different storage types
    storage_types = ['pandas', 'sqlite', 'dict', 'hybrid']
    
    for storage_type in storage_types:
        print(f"\nTesting {storage_type.upper()} storage:")
        print("-" * 40)
        
        parser = FinancialDataParser(storage_type=storage_type)
        
        # Create large synthetic dataset
        large_df = create_synthetic_financial_data()
        large_df = pd.concat([large_df] * 10, ignore_index=True)  # 10x larger
        
        # Store data
        start_time = time.time()
        parser.storage.store_data('large_dataset', large_df)
        store_time = time.time() - start_time
        
        # Query performance
        start_time = time.time()
        results = parser.query_data('large_dataset', {'Account_Type': 'Cash'})
        query_time = time.time() - start_time
        
        # Aggregation performance
        start_time = time.time()
        agg_results = parser.aggregate_data(
            'large_dataset',
            group_by=['Account_Type'],
            measures={'Amount_USD': 'sum'}
        )
        agg_time = time.time() - start_time
        
        print(f"  Store time: {store_time:.4f}s")
        print(f"  Query time: {query_time:.4f}s")
        print(f"  Aggregation time: {agg_time:.4f}s")
        print(f"  Memory usage: {large_df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
        
        parser.close()

if __name__ == "__main__":
    import time
    
    # Run advanced parsing demonstration
    advanced_format_parsing()
    
    # Run advanced data analysis
    advanced_data_analysis()
    
    # Run error handling demonstration
    demonstrate_error_handling()
    
    # Run performance optimization
    demonstrate_performance_optimization()
    
    print("\n" + "="*80)
    print("ADVANCED PARSING EXAMPLE COMPLETE")
    print("="*80) 