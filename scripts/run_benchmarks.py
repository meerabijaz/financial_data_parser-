#!/usr/bin/env python3
"""
Run benchmarks and demonstrations for the Financial Data Parser
"""

import sys
import os
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.excel_processor import FinancialDataParser

def run_basic_demo():
    """Run basic demonstration"""
    print("="*80)
    print("FINANCIAL DATA PARSER - BASIC DEMONSTRATION")
    print("="*80)
    
    # Initialize parser
    parser = FinancialDataParser(storage_type='hybrid')
    
    # Define file paths
    file_paths = [
        'data/sample/KH_Bank.XLSX',
        'data/sample/Customer_Ledger_Entries_FULL.xlsx'
    ]
    
    try:
        # Process files
        print("\nProcessing Excel files...")
        start_time = time.time()
        results = parser.process_files(file_paths, analyze_types=True, parse_formats=True)
        processing_time = time.time() - start_time
        
        print(f"\nProcessing completed in {processing_time:.2f} seconds")
        print(f"Files processed: {results['files_processed']}")
        print(f"Total sheets: {results['total_sheets']}")
        print(f"Total rows: {results['total_rows']:,}")
        
        # Display summary
        summary = parser.get_processing_summary()
        print(f"\nStorage type: {summary['storage_type']}")
        print(f"Datasets available: {', '.join(summary['datasets'])}")
        
        # Run performance benchmark
        if summary['datasets']:
            print(f"\nRunning performance benchmark on {summary['datasets'][0]}...")
            parser.run_performance_benchmark(summary['datasets'][0])
        
        # Export results
        print("\nExporting results...")
        parser.export_results()
        print("Results exported to data/processed/")
        
    except Exception as e:
        print(f"Error during processing: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        parser.close()

def run_advanced_demo():
    """Run advanced demonstration"""
    print("\n" + "="*80)
    print("FINANCIAL DATA PARSER - ADVANCED DEMONSTRATION")
    print("="*80)
    
    # Import and run advanced parsing example
    try:
        from examples.advanced_parsing import advanced_format_parsing, advanced_data_analysis
        advanced_format_parsing()
        advanced_data_analysis()
    except ImportError:
        print("Advanced parsing example not available")

def run_performance_demo():
    """Run performance demonstration"""
    print("\n" + "="*80)
    print("FINANCIAL DATA PARSER - PERFORMANCE DEMONSTRATION")
    print("="*80)
    
    # Import and run performance demo
    try:
        from examples.performance_demo import benchmark_storage_strategies, benchmark_processing_pipeline
        benchmark_storage_strategies()
        benchmark_processing_pipeline()
    except ImportError:
        print("Performance demo not available")

def run_tests():
    """Run test suite"""
    print("\n" + "="*80)
    print("FINANCIAL DATA PARSER - TEST SUITE")
    print("="*80)
    
    import unittest
    
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

def main():
    """Main function to run all demonstrations"""
    print("Financial Data Parser - Comprehensive Demonstration")
    print("="*80)
    
    # Check if sample files exist
    sample_files = [
        'data/sample/KH_Bank.XLSX',
        'data/sample/Customer_Ledger_Entries_FULL.xlsx'
    ]
    
    missing_files = [f for f in sample_files if not Path(f).exists()]
    if missing_files:
        print(f"Warning: Sample files not found: {missing_files}")
        print("Some demonstrations may not work without sample data.")
        print()
    
    # Run demonstrations
    try:
        # Basic demo
        run_basic_demo()
        
        # Advanced demo
        run_advanced_demo()
        
        # Performance demo
        run_performance_demo()
        
        # Run tests
        tests_passed = run_tests()
        
        print("\n" + "="*80)
        print("DEMONSTRATION COMPLETE")
        print("="*80)
        print(f"Tests passed: {tests_passed}")
        print("Check the data/processed/ directory for exported results.")
        
    except KeyboardInterrupt:
        print("\nDemonstration interrupted by user.")
    except Exception as e:
        print(f"\nError during demonstration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 