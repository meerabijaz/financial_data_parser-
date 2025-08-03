#!/usr/bin/env python3
"""
Performance Demo for Financial Data Parser

This example demonstrates performance benchmarking and optimization
techniques for different storage strategies and processing approaches.
"""

import sys
import os
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import psutil
import gc

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.excel_processor import FinancialDataParser
from src.core.data_storage import DataStorage

def benchmark_storage_strategies():
    """Benchmark different storage strategies."""
    print("="*80)
    print("STORAGE STRATEGY BENCHMARKING")
    print("="*80)
    
    # Create test dataset
    print("Creating test dataset...")
    test_data = create_large_test_dataset(10000)
    
    storage_types = ['pandas', 'sqlite', 'dict', 'hybrid']
    results = {}
    
    for storage_type in storage_types:
        print(f"\nTesting {storage_type.upper()} storage:")
        print("-" * 50)
        
        # Measure memory before
        process = psutil.Process()
        memory_before = process.memory_info().rss / 1024 / 1024
        
        # Initialize storage
        start_time = time.time()
        storage = DataStorage(storage_type)
        init_time = time.time() - start_time
        
        # Store data
        start_time = time.time()
        storage.store_data('test_dataset', test_data)
        store_time = time.time() - start_time
        
        # Measure memory after storage
        memory_after = process.memory_info().rss / 1024 / 1024
        memory_used = memory_after - memory_before
        
        # Benchmark queries
        query_times = []
        
        # Simple query
        start_time = time.time()
        results_simple = storage.query_by_criteria('test_dataset', {'Account_Type': 'Cash'})
        query_times.append(time.time() - start_time)
        
        # Range query
        start_time = time.time()
        results_range = storage.query_by_criteria('test_dataset', {
            'Amount_USD': {'min': 1000, 'max': 2000}
        })
        query_times.append(time.time() - start_time)
        
        # Complex query
        start_time = time.time()
        results_complex = storage.query_by_criteria('test_dataset', {
            'Account_Type': 'Cash',
            'Amount_USD': {'min': 500, 'max': 1500}
        })
        query_times.append(time.time() - start_time)
        
        # Aggregation
        start_time = time.time()
        agg_results = storage.aggregate_data(
            'test_dataset',
            group_by=['Account_Type'],
            measures={'Amount_USD': 'sum'}
        )
        agg_time = time.time() - start_time
        
        # Store results
        results[storage_type] = {
            'init_time': init_time,
            'store_time': store_time,
            'memory_used_mb': memory_used,
            'query_times': query_times,
            'agg_time': agg_time,
            'dataset_info': storage.get_dataset_info('test_dataset')
        }
        
        print(f"  Init time: {init_time:.4f}s")
        print(f"  Store time: {store_time:.4f}s")
        print(f"  Memory used: {memory_used:.2f} MB")
        print(f"  Simple query: {query_times[0]:.4f}s")
        print(f"  Range query: {query_times[1]:.4f}s")
        print(f"  Complex query: {query_times[2]:.4f}s")
        print(f"  Aggregation: {agg_time:.4f}s")
        
        storage.close()
        gc.collect()  # Force garbage collection
    
    # Display comparison
    print("\n" + "="*80)
    print("PERFORMANCE COMPARISON")
    print("="*80)
    
    comparison_df = pd.DataFrame(results).T
    print(comparison_df)
    
    return results

def benchmark_processing_pipeline():
    """Benchmark the complete processing pipeline."""
    print("\n" + "="*80)
    print("PROCESSING PIPELINE BENCHMARKING")
    print("="*80)
    
    # Create test files
    test_files = create_test_excel_files()
    
    pipeline_results = {}
    
    for storage_type in ['pandas', 'hybrid']:
        print(f"\nTesting {storage_type.upper()} pipeline:")
        print("-" * 50)
        
        # Measure memory before
        process = psutil.Process()
        memory_before = process.memory_info().rss / 1024 / 1024
        
        # Initialize parser
        start_time = time.time()
        parser = FinancialDataParser(storage_type=storage_type)
        init_time = time.time() - start_time
        
        # Process files
        start_time = time.time()
        results = parser.process_files(test_files, analyze_types=True, parse_formats=True)
        process_time = time.time() - start_time
        
        # Measure memory after
        memory_after = process.memory_info().rss / 1024 / 1024
        memory_used = memory_after - memory_before
        
        # Benchmark queries
        summary = parser.get_processing_summary()
        if summary['datasets']:
            dataset_name = summary['datasets'][0]
            
            # Query benchmark
            start_time = time.time()
            query_results = parser.query_data(dataset_name, limit=1000)
            query_time = time.time() - start_time
            
            # Aggregation benchmark
            start_time = time.time()
            agg_results = parser.aggregate_data(
                dataset_name,
                group_by=['Account_Type'],
                measures={'Amount_USD': 'sum'}
            )
            agg_time = time.time() - start_time
        else:
            query_time = agg_time = 0
        
        pipeline_results[storage_type] = {
            'init_time': init_time,
            'process_time': process_time,
            'memory_used_mb': memory_used,
            'query_time': query_time,
            'agg_time': agg_time,
            'files_processed': results['files_processed'],
            'total_rows': results['total_rows']
        }
        
        print(f"  Init time: {init_time:.4f}s")
        print(f"  Process time: {process_time:.4f}s")
        print(f"  Memory used: {memory_used:.2f} MB")
        print(f"  Query time: {query_time:.4f}s")
        print(f"  Aggregation time: {agg_time:.4f}s")
        print(f"  Files processed: {results['files_processed']}")
        print(f"  Total rows: {results['total_rows']:,}")
        
        parser.close()
        gc.collect()
    
    return pipeline_results

def benchmark_memory_optimization():
    """Benchmark memory optimization techniques."""
    print("\n" + "="*80)
    print("MEMORY OPTIMIZATION BENCHMARKING")
    print("="*80)
    
    # Create large dataset
    large_data = create_large_test_dataset(50000)
    
    optimization_results = {}
    
    # Test different data types
    data_types = ['object', 'category', 'string']
    
    for dtype in data_types:
        print(f"\nTesting {dtype.upper()} optimization:")
        print("-" * 50)
        
        # Create copy with specific dtype
        test_data = large_data.copy()
        
        if dtype == 'category':
            # Convert string columns to category
            for col in test_data.select_dtypes(include=['object']).columns:
                test_data[col] = test_data[col].astype('category')
        elif dtype == 'string':
            # Convert to string type (pandas 1.0+)
            for col in test_data.select_dtypes(include=['object']).columns:
                test_data[col] = test_data[col].astype('string')
        
        # Measure memory usage
        memory_usage = test_data.memory_usage(deep=True)
        total_memory = memory_usage.sum() / 1024 / 1024
        
        # Measure processing time
        start_time = time.time()
        storage = DataStorage('hybrid')
        storage.store_data('optimized_dataset', test_data)
        store_time = time.time() - start_time
        
        # Measure query performance
        start_time = time.time()
        query_results = storage.query_by_criteria('optimized_dataset', {'Account_Type': 'Cash'})
        query_time = time.time() - start_time
        
        optimization_results[dtype] = {
            'total_memory_mb': total_memory,
            'store_time': store_time,
            'query_time': query_time,
            'memory_breakdown': memory_usage.to_dict()
        }
        
        print(f"  Total memory: {total_memory:.2f} MB")
        print(f"  Store time: {store_time:.4f}s")
        print(f"  Query time: {query_time:.4f}s")
        
        storage.close()
        gc.collect()
    
    return optimization_results

def benchmark_concurrent_processing():
    """Benchmark concurrent processing capabilities."""
    print("\n" + "="*80)
    print("CONCURRENT PROCESSING BENCHMARKING")
    print("="*80)
    
    import concurrent.futures
    import threading
    
    # Create multiple test datasets
    datasets = []
    for i in range(5):
        data = create_large_test_dataset(2000)
        datasets.append((f'dataset_{i}', data))
    
    def process_dataset(dataset_info):
        """Process a single dataset."""
        name, data = dataset_info
        
        start_time = time.time()
        storage = DataStorage('hybrid')
        storage.store_data(name, data)
        
        # Perform some operations
        query_results = storage.query_by_criteria(name, {'Account_Type': 'Cash'})
        agg_results = storage.aggregate_data(name, ['Account_Type'], {'Amount_USD': 'sum'})
        
        storage.close()
        return time.time() - start_time
    
    # Sequential processing
    print("Sequential processing:")
    start_time = time.time()
    sequential_times = []
    for dataset in datasets:
        time_taken = process_dataset(dataset)
        sequential_times.append(time_taken)
    sequential_total = time.time() - start_time
    
    print(f"  Total time: {sequential_total:.4f}s")
    print(f"  Average per dataset: {np.mean(sequential_times):.4f}s")
    
    # Concurrent processing
    print("\nConcurrent processing:")
    start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        concurrent_times = list(executor.map(process_dataset, datasets))
    concurrent_total = time.time() - start_time
    
    print(f"  Total time: {concurrent_total:.4f}s")
    print(f"  Average per dataset: {np.mean(concurrent_times):.4f}s")
    print(f"  Speedup: {sequential_total / concurrent_total:.2f}x")

def create_large_test_dataset(size=10000):
    """Create a large test dataset for benchmarking."""
    np.random.seed(42)
    
    # Generate data
    dates = [datetime(2023, 1, 1) + timedelta(days=i) for i in range(size)]
    
    data = {
        'Transaction_Date': dates,
        'Account_Type': np.random.choice(['Cash', 'Accounts Receivable', 'Inventory', 'Equipment'], size),
        'Transaction_Type': np.random.choice(['Payment', 'Receipt', 'Purchase', 'Sale'], size),
        'Description': [f'Transaction {i+1}' for i in range(size)],
        'Amount_USD': np.random.normal(1000, 500, size),
        'Amount_EUR': np.random.normal(850, 425, size),
        'Reference': [f'REF-{i+1:06d}' for i in range(size)]
    }
    
    return pd.DataFrame(data)

def create_test_excel_files():
    """Create test Excel files for benchmarking."""
    import tempfile
    import os
    
    test_files = []
    
    # Create multiple test files
    for i in range(3):
        # Create test data
        data = create_large_test_dataset(5000)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            data.to_excel(tmp.name, index=False)
            test_files.append(tmp.name)
    
    return test_files

def generate_performance_report(results):
    """Generate a comprehensive performance report."""
    print("\n" + "="*80)
    print("PERFORMANCE REPORT")
    print("="*80)
    
    # Storage strategy comparison
    if 'storage_strategies' in results:
        print("\nStorage Strategy Comparison:")
        print("-" * 40)
        df = pd.DataFrame(results['storage_strategies']).T
        print(df[['store_time', 'memory_used_mb', 'agg_time']].round(4))
    
    # Pipeline comparison
    if 'pipeline' in results:
        print("\nPipeline Performance:")
        print("-" * 40)
        df = pd.DataFrame(results['pipeline']).T
        print(df[['process_time', 'memory_used_mb', 'query_time']].round(4))
    
    # Memory optimization
    if 'memory_optimization' in results:
        print("\nMemory Optimization:")
        print("-" * 40)
        df = pd.DataFrame(results['memory_optimization']).T
        print(df[['total_memory_mb', 'store_time', 'query_time']].round(4))
    
    # Recommendations
    print("\nRecommendations:")
    print("-" * 40)
    print("1. Use 'hybrid' storage for balanced performance")
    print("2. Convert string columns to 'category' for memory efficiency")
    print("3. Use concurrent processing for multiple files")
    print("4. Monitor memory usage for large datasets")

def main():
    """Run all performance benchmarks."""
    results = {}
    
    try:
        # Run storage strategy benchmarks
        results['storage_strategies'] = benchmark_storage_strategies()
        
        # Run pipeline benchmarks
        results['pipeline'] = benchmark_processing_pipeline()
        
        # Run memory optimization benchmarks
        results['memory_optimization'] = benchmark_memory_optimization()
        
        # Run concurrent processing benchmarks
        benchmark_concurrent_processing()
        
        # Generate report
        generate_performance_report(results)
        
    except Exception as e:
        print(f"Error during benchmarking: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 