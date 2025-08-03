#!/usr/bin/env python3
"""
Basic Usage Example for Financial Data Parser

This example demonstrates the core functionality of the financial data parsing system.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.excel_processor import FinancialDataParser

def basic_usage_example():
    """Demonstrate basic usage of the financial data parser."""
    
    print("="*80)
    print("FINANCIAL DATA PARSER - BASIC USAGE EXAMPLE")
    print("="*80)
    
    # Initialize the parser
    parser = FinancialDataParser(storage_type='hybrid')
    
    # Define file paths
    file_paths = [
        'data/sample/KH_Bank.XLSX',
        'data/sample/Customer_Ledger_Entries_FULL.xlsx'
    ]
    
    try:
        # Step 1: Process files with type detection and format parsing
        print("\n1. PROCESSING FILES...")
        results = parser.process_files(
            file_paths, 
            analyze_types=True, 
            parse_formats=True
        )
        
        # Step 2: Display processing summary
        print("\n2. PROCESSING SUMMARY")
        summary = parser.get_processing_summary()
        print(f"Storage type: {summary['storage_type']}")
        print(f"Total datasets: {summary['total_datasets']}")
        print(f"Available datasets: {', '.join(summary['datasets'])}")
        
        # Step 3: Query data examples
        print("\n3. QUERY EXAMPLES")
        if summary['datasets']:
            # Example 1: Simple query
            dataset_name = summary['datasets'][0]
            print(f"\nQuerying dataset: {dataset_name}")
            
            # Get first few rows
            sample_data = parser.query_data(dataset_name, limit=5)
            print(f"Sample data (first 5 rows):")
            print(sample_data.head())
            
            # Example 2: Query with filters (if numeric columns exist)
            df = parser.storage.data[dataset_name]
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            
            if numeric_cols:
                print(f"\nQuerying with numeric filter on column: {numeric_cols[0]}")
                # Get rows where the first numeric column is greater than its median
                median_val = df[numeric_cols[0]].median()
                filtered_data = parser.query_data(
                    dataset_name, 
                    filters={numeric_cols[0]: {'min': median_val}},
                    limit=10
                )
                print(f"Rows with {numeric_cols[0]} > {median_val:.2f}: {len(filtered_data)}")
        
        # Step 4: Aggregation examples
        print("\n4. AGGREGATION EXAMPLES")
        if summary['datasets']:
            dataset_name = summary['datasets'][0]
            df = parser.storage.data[dataset_name]
            
            # Find string columns for grouping
            string_cols = df.select_dtypes(include=['object']).columns.tolist()
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            
            if string_cols and numeric_cols:
                print(f"\nAggregating by: {string_cols[0]}")
                print(f"Measuring: {numeric_cols[0]}")
                
                agg_results = parser.aggregate_data(
                    dataset_name,
                    group_by=[string_cols[0]],
                    measures={numeric_cols[0]: 'sum'}
                )
                print("Aggregation results:")
                print(agg_results.head())
        
        # Step 5: Performance benchmark
        print("\n5. PERFORMANCE BENCHMARK")
        if summary['datasets']:
            parser.run_performance_benchmark(summary['datasets'][0])
        
        # Step 6: Export results
        print("\n6. EXPORTING RESULTS")
        parser.export_results()
        print("Results exported to data/processed/")
        
    except Exception as e:
        print(f"Error during processing: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        parser.close()

def demonstrate_type_detection():
    """Demonstrate type detection capabilities."""
    print("\n" + "="*80)
    print("TYPE DETECTION DEMONSTRATION")
    print("="*80)
    
    from src.core.type_detector import DataTypeDetector
    import pandas as pd
    
    detector = DataTypeDetector()
    
    # Test data with various formats
    test_data = {
        'amounts': ['$1,234.56', '(2,500.00)', '€1.234,56', '1.5M', '₹1,23,456'],
        'dates': ['12/31/2023', '2023-12-31', 'Q4 2023', 'Dec-23', '44927'],
        'descriptions': ['Account Receivable', 'Cash Payment', 'Bank Transfer', 'Invoice #12345'],
        'percentages': ['15.5%', '(2.3%)', '0.25%', '100%']
    }
    
    for col_name, values in test_data.items():
        print(f"\nTesting column: {col_name}")
        print(f"Sample values: {values}")
        
        # Create a pandas Series
        series = pd.Series(values)
        
        # Analyze the column
        data_type, confidence, subtype_info = detector.analyze_column(series)
        
        print(f"Detected type: {data_type}")
        print(f"Confidence: {confidence:.2f}")
        print(f"Subtype: {subtype_info.get('subtype', 'unknown')}")
        
        # Get detailed analysis
        analysis = detector.get_column_analysis_report(series)
        print(f"Analysis: {analysis}")

def demonstrate_format_parsing():
    """Demonstrate format parsing capabilities."""
    print("\n" + "="*80)
    print("FORMAT PARSING DEMONSTRATION")
    print("="*80)
    
    from src.core.format_parser import FormatParser
    
    parser = FormatParser()
    
    # Test amount parsing
    test_amounts = [
        '$1,234.56',
        '(2,500.00)',
        '€1.234,56',
        '1.5M',
        '₹1,23,456',
        '15.5%',
        '2.5:1',
        '100-200'
    ]
    
    print("\nAmount Parsing Examples:")
    for amount in test_amounts:
        parsed = parser.parse_amount(amount)
        formatted = parser.format_amount_for_display(parsed, 'currency')
        print(f"  {amount} -> {parsed['value']} ({parsed['format']}) -> {formatted}")
    
    # Test date parsing
    test_dates = [
        '12/31/2023',
        '2023-12-31',
        'Q4 2023',
        'Dec-23',
        '44927'
    ]
    
    print("\nDate Parsing Examples:")
    for date_str in test_dates:
        parsed = parser.parse_date(date_str)
        if parsed['value']:
            print(f"  {date_str} -> {parsed['value']} ({parsed['format']})")
        else:
            print(f"  {date_str} -> Error: {parsed.get('error', 'Unknown')}")

if __name__ == "__main__":
    # Run basic usage example
    basic_usage_example()
    
    # Run demonstrations
    demonstrate_type_detection()
    demonstrate_format_parsing()
    
    print("\n" + "="*80)
    print("BASIC USAGE EXAMPLE COMPLETE")
    print("="*80)
