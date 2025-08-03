import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime
import json
from collections import defaultdict
import pickle

class DataStorage:
    def __init__(self, storage_type='pandas'):
        """
        Initialize data storage system.
        
        Args:
            storage_type (str): Type of storage ('pandas', 'sqlite', 'dict', 'hybrid')
        """
        self.storage_type = storage_type
        self.data = {}
        self.indexes = {}
        self.metadata = {}
        self.sqlite_conn = None
        
        if storage_type == 'sqlite':
            self._init_sqlite()

    def _init_sqlite(self):
        """Initialize SQLite in-memory database."""
        self.sqlite_conn = sqlite3.connect(':memory:')
        self.sqlite_conn.execute("PRAGMA foreign_keys = ON")

    def store_data(self, dataset_name, dataframe, column_types=None):
        """
        Stores data with optimized indexing.
        
        Args:
            dataset_name (str): Name of the dataset
            dataframe (pd.DataFrame): Data to store
            column_types (dict): Column type information
        """
        if self.storage_type == 'pandas':
            self._store_pandas(dataset_name, dataframe, column_types)
        elif self.storage_type == 'sqlite':
            self._store_sqlite(dataset_name, dataframe, column_types)
        elif self.storage_type == 'dict':
            self._store_dict(dataset_name, dataframe, column_types)
        elif self.storage_type == 'hybrid':
            self._store_hybrid(dataset_name, dataframe, column_types)

    def _store_pandas(self, dataset_name, dataframe, column_types):
        """Store data using pandas with MultiIndex."""
        # Store main data
        self.data[dataset_name] = dataframe.copy()
        
        # Store metadata
        self.metadata[dataset_name] = {
            'column_types': column_types or {},
            'shape': dataframe.shape,
            'memory_usage': dataframe.memory_usage(deep=True).sum(),
            'stored_at': datetime.now()
        }
        
        # Create indexes for fast lookup
        self.indexes[dataset_name] = {}
        
        # Index by data types
        for col, dtype in dataframe.dtypes.items():
            if dtype in ['int64', 'float64']:
                # Numeric index
                self.indexes[dataset_name][f'{col}_numeric'] = dataframe[col].sort_values().index
            elif dtype == 'object':
                # String index
                self.indexes[dataset_name][f'{col}_string'] = dataframe[col].value_counts().index.tolist()

    def _store_sqlite(self, dataset_name, dataframe, column_types):
        """Store data in SQLite with optimized indexes."""
        # Create table
        table_name = dataset_name.replace(' ', '_').lower()
        
        # Generate CREATE TABLE statement
        columns = []
        for col in dataframe.columns:
            dtype = dataframe[col].dtype
            if dtype == 'int64':
                sql_type = 'INTEGER'
            elif dtype == 'float64':
                sql_type = 'REAL'
            elif dtype == 'object':
                sql_type = 'TEXT'
            else:
                sql_type = 'TEXT'
            columns.append(f'"{col}" {sql_type}')
        
        create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(columns)})"
        self.sqlite_conn.execute(create_sql)
        
        # Insert data
        dataframe.to_sql(table_name, self.sqlite_conn, if_exists='replace', index=False)
        
        # Create indexes for frequently queried columns
        for col in dataframe.columns:
            if dataframe[col].dtype in ['int64', 'float64']:
                self.sqlite_conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_{col} ON {table_name} ({col})")
        
        # Store metadata
        self.metadata[dataset_name] = {
            'table_name': table_name,
            'column_types': column_types or {},
            'shape': dataframe.shape,
            'stored_at': datetime.now()
        }

    def _store_dict(self, dataset_name, dataframe, column_types):
        """Store data using dictionary-based indexing."""
        # Convert to records for fast lookup
        records = dataframe.to_dict('records')
        self.data[dataset_name] = records
        
        # Create specialized indexes
        self.indexes[dataset_name] = {
            'date_index': defaultdict(list),
            'amount_index': defaultdict(list),
            'category_index': defaultdict(list),
            'range_index': {}
        }
        
        # Build indexes
        for i, record in enumerate(records):
            for col, value in record.items():
                if pd.notna(value):
                    # Date index
                    if isinstance(value, (datetime, pd.Timestamp)):
                        date_key = value.date()
                        self.indexes[dataset_name]['date_index'][date_key].append(i)
                    
                    # Amount index (for numeric values)
                    if isinstance(value, (int, float)):
                        amount_key = round(value, -2)  # Round to nearest 100
                        self.indexes[dataset_name]['amount_index'][amount_key].append(i)
                    
                    # Category index (for string values)
                    if isinstance(value, str):
                        category_key = value.lower()[:20]  # First 20 chars
                        self.indexes[dataset_name]['category_index'][category_key].append(i)
        
        # Store metadata
        self.metadata[dataset_name] = {
            'column_types': column_types or {},
            'shape': dataframe.shape,
            'stored_at': datetime.now()
        }

    def _store_hybrid(self, dataset_name, dataframe, column_types):
        """Store data using hybrid approach (pandas + specialized indexes)."""
        # Store main data in pandas
        self.data[dataset_name] = dataframe.copy()
        
        # Create specialized indexes
        self.indexes[dataset_name] = {
            'date_ranges': {},
            'amount_ranges': {},
            'category_lookup': defaultdict(list),
            'hash_indexes': {}
        }
        
        # Build range indexes for dates
        date_columns = [col for col in dataframe.columns if dataframe[col].dtype == 'object' and 
                       dataframe[col].str.contains(r'\d{4}-\d{2}-\d{2}', na=False).any()]
        
        for col in date_columns:
            try:
                date_series = pd.to_datetime(dataframe[col], errors='coerce')
                if not date_series.isna().all():
                    self.indexes[dataset_name]['date_ranges'][col] = {
                        'min': date_series.min(),
                        'max': date_series.max(),
                        'values': date_series
                    }
            except:
                pass
        
        # Build range indexes for amounts
        numeric_columns = dataframe.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            self.indexes[dataset_name]['amount_ranges'][col] = {
                'min': dataframe[col].min(),
                'max': dataframe[col].max(),
                'percentiles': dataframe[col].quantile([0.25, 0.5, 0.75]).to_dict()
            }
        
        # Build category lookup
        string_columns = dataframe.select_dtypes(include=['object']).columns
        for col in string_columns:
            unique_values = dataframe[col].dropna().unique()
            for value in unique_values:
                mask = dataframe[col] == value
                self.indexes[dataset_name]['category_lookup'][f"{col}_{value}"] = mask[mask].index.tolist()
        
        # Store metadata
        self.metadata[dataset_name] = {
            'column_types': column_types or {},
            'shape': dataframe.shape,
            'memory_usage': dataframe.memory_usage(deep=True).sum(),
            'stored_at': datetime.now()
        }

    def query_by_criteria(self, dataset_name, filters, limit=None):
        """
        Query data by multiple criteria with optimized performance.
        
        Args:
            dataset_name (str): Name of the dataset to query
            filters (dict): Filter criteria
            limit (int): Maximum number of results
            
        Returns:
            pd.DataFrame: Filtered results
        """
        if dataset_name not in self.data:
            return pd.DataFrame()
        
        if self.storage_type == 'pandas':
            return self._query_pandas(dataset_name, filters, limit)
        elif self.storage_type == 'sqlite':
            return self._query_sqlite(dataset_name, filters, limit)
        elif self.storage_type == 'dict':
            return self._query_dict(dataset_name, filters, limit)
        elif self.storage_type == 'hybrid':
            return self._query_hybrid(dataset_name, filters, limit)

    def _query_pandas(self, dataset_name, filters, limit):
        """Query using pandas filtering."""
        df = self.data[dataset_name]
        
        # Build mask for each filter
        mask = pd.Series([True] * len(df))
        
        for column, condition in filters.items():
            if column in df.columns:
                if isinstance(condition, dict):
                    # Range query
                    if 'min' in condition:
                        mask &= (df[column] >= condition['min'])
                    if 'max' in condition:
                        mask &= (df[column] <= condition['max'])
                    if 'in' in condition:
                        mask &= df[column].isin(condition['in'])
                else:
                    # Exact match
                    mask &= (df[column] == condition)
        
        result = df[mask]
        if limit:
            result = result.head(limit)
        
        return result

    def _query_sqlite(self, dataset_name, filters, limit):
        """Query using SQLite."""
        table_name = self.metadata[dataset_name]['table_name']
        
        # Build WHERE clause
        conditions = []
        for column, condition in filters.items():
            if isinstance(condition, dict):
                if 'min' in condition:
                    conditions.append(f'"{column}" >= {condition["min"]}')
                if 'max' in condition:
                    conditions.append(f'"{column}" <= {condition["max"]}')
                if 'in' in condition:
                    values = ','.join([f"'{v}'" for v in condition['in']])
                    conditions.append(f'"{column}" IN ({values})')
            else:
                conditions.append(f'"{column}" = "{condition}"')
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        limit_clause = f' LIMIT {limit}' if limit else ''
        
        query = f'SELECT * FROM {table_name} WHERE {where_clause}{limit_clause}'
        
        return pd.read_sql_query(query, self.sqlite_conn)

    def _query_dict(self, dataset_name, filters, limit):
        """Query using dictionary-based lookup."""
        records = self.data[dataset_name]
        indexes = self.indexes[dataset_name]
        
        # Find matching indices
        matching_indices = set(range(len(records)))
        
        for column, condition in filters.items():
            if isinstance(condition, dict):
                if 'min' in condition or 'max' in condition:
                    # Use amount index
                    for amount_key, indices in indexes['amount_index'].items():
                        if 'min' in condition and amount_key < condition['min']:
                            continue
                        if 'max' in condition and amount_key > condition['max']:
                            continue
                        matching_indices &= set(indices)
            else:
                # Use category index
                category_key = f"{column}_{condition}"
                if category_key in indexes['category_index']:
                    matching_indices &= set(indexes['category_index'][category_key])
                else:
                    matching_indices = set()  # No matches
        
        # Get results
        if limit:
            results = [records[i] for i in list(matching_indices)[:limit]]
        else:
            results = [records[i] for i in list(matching_indices)]
        return pd.DataFrame(results)

    def _query_hybrid(self, dataset_name, filters, limit):
        """Query using hybrid approach."""
        df = self.data[dataset_name]
        indexes = self.indexes[dataset_name]
        
        # Use indexes for efficient filtering
        mask = pd.Series([True] * len(df))
        
        for column, condition in filters.items():
            if column in df.columns:
                if isinstance(condition, dict):
                    # Use range indexes if available
                    if column in indexes['amount_ranges']:
                        range_info = indexes['amount_ranges'][column]
                        if 'min' in condition and condition['min'] > range_info['min']:
                            mask &= (df[column] >= condition['min'])
                        if 'max' in condition and condition['max'] < range_info['max']:
                            mask &= (df[column] <= condition['max'])
                    elif column in indexes['date_ranges']:
                        range_info = indexes['date_ranges'][column]
                        if 'min' in condition:
                            mask &= (range_info['values'] >= condition['min'])
                        if 'max' in condition:
                            mask &= (range_info['values'] <= condition['max'])
                else:
                    # Use category lookup
                    category_key = f"{column}_{condition}"
                    if category_key in indexes['category_lookup']:
                        matching_indices = indexes['category_lookup'][category_key]
                        mask &= df.index.isin(matching_indices)
        
        result = df[mask]
        if limit:
            result = result.head(limit)
        
        return result

    def aggregate_data(self, dataset_name, group_by, measures, filters=None):
        """
        Aggregate data with optimized performance.
        
        Args:
            dataset_name (str): Name of the dataset
            group_by (list): Columns to group by
            measures (dict): Aggregation measures {column: function}
            filters (dict): Optional filters
            
        Returns:
            pd.DataFrame: Aggregated results
        """
        if dataset_name not in self.data:
            return pd.DataFrame()
        
        # Apply filters first
        if filters:
            data = self.query_by_criteria(dataset_name, filters)
        else:
            data = self.data[dataset_name]
        
        # Perform aggregation
        if self.storage_type == 'sqlite':
            return self._aggregate_sqlite(dataset_name, group_by, measures, filters)
        else:
            return self._aggregate_pandas(data, group_by, measures)

    def _aggregate_pandas(self, data, group_by, measures):
        """Aggregate using pandas."""
        return data.groupby(group_by).agg(measures).reset_index()

    def _aggregate_sqlite(self, dataset_name, group_by, measures, filters):
        """Aggregate using SQLite."""
        table_name = self.metadata[dataset_name]['table_name']
        
        # Build SELECT clause
        select_cols = group_by + [f'{func}({col}) as {col}_{func}' 
                                 for col, func in measures.items()]
        
        # Build WHERE clause
        where_clause = ''
        if filters:
            conditions = []
            for column, condition in filters.items():
                if isinstance(condition, dict):
                    if 'min' in condition:
                        conditions.append(f'"{column}" >= {condition["min"]}')
                    if 'max' in condition:
                        conditions.append(f'"{column}" <= {condition["max"]}')
                else:
                    conditions.append(f'"{column}" = "{condition}"')
            where_clause = ' WHERE ' + ' AND '.join(conditions)
        
        # Build GROUP BY clause
        group_clause = ' GROUP BY ' + ', '.join([f'"{col}"' for col in group_by])
        
        query = f'SELECT {", ".join(select_cols)} FROM {table_name}{where_clause}{group_clause}'
        
        return pd.read_sql_query(query, self.sqlite_conn)

    def get_dataset_info(self, dataset_name):
        """Get comprehensive information about a dataset."""
        if dataset_name not in self.data:
            return {}
        
        info = {
            'name': dataset_name,
            'storage_type': self.storage_type,
            'metadata': self.metadata.get(dataset_name, {}),
            'indexes': list(self.indexes.get(dataset_name, {}).keys())
        }
        
        if self.storage_type == 'pandas':
            df = self.data[dataset_name]
            info.update({
                'shape': df.shape,
                'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
                'columns': list(df.columns),
                'dtypes': df.dtypes.to_dict()
            })
        
        return info

    def export_data(self, dataset_name, format_type='csv', **kwargs):
        """Export dataset to various formats."""
        if dataset_name not in self.data:
            return None
        
        if self.storage_type == 'sqlite':
            table_name = self.metadata[dataset_name]['table_name']
            df = pd.read_sql_query(f'SELECT * FROM {table_name}', self.sqlite_conn)
        else:
            df = self.data[dataset_name]
        
        if format_type == 'csv':
            return df.to_csv(**kwargs)
        elif format_type == 'json':
            return df.to_json(**kwargs)
        elif format_type == 'excel':
            return df.to_excel(**kwargs)
        elif format_type == 'pickle':
            return pickle.dumps(df)
        
        return None

    def close(self):
        """Clean up resources."""
        if self.sqlite_conn:
            self.sqlite_conn.close()
