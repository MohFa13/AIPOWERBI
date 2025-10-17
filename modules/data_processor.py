"""
Data Processor Module

Handles data loading, preprocessing, and analysis for the Power BI dashboard generator.
Supports CSV and Excel file formats with comprehensive error handling.
"""

import pandas as pd
import numpy as np
import io
import os
from typing import Dict, Any, List, Optional, Union
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Handles all data processing operations including loading, cleaning, and analysis
    """
    
    def __init__(self):
        """Initialize the data processor"""
        self.supported_formats = ['.csv', '.xlsx', '.xls']
        self.max_file_size = 200 * 1024 * 1024  # 200MB limit
        
    def load_dataset(self, uploaded_file) -> pd.DataFrame:
        """
        Load dataset from uploaded file
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            pd.DataFrame: Loaded dataset
            
        Raises:
            ValueError: If file format is not supported or file is too large
            Exception: If file cannot be read
        """
        try:
            # Check file size
            if uploaded_file.size > self.max_file_size:
                raise ValueError(f"File size ({uploaded_file.size / 1024 / 1024:.2f} MB) exceeds maximum limit of {self.max_file_size / 1024 / 1024} MB")
            
            # Get file extension
            file_extension = os.path.splitext(uploaded_file.name)[1].lower()
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}. Supported formats: {', '.join(self.supported_formats)}")
            
            # Reset file pointer
            uploaded_file.seek(0)
            
            # Load based on file type
            if file_extension == '.csv':
                dataset = self._load_csv(uploaded_file)
            elif file_extension in ['.xlsx', '.xls']:
                dataset = self._load_excel(uploaded_file)
            else:
                raise ValueError(f"Unexpected file format: {file_extension}")
            
            # Basic validation
            if dataset.empty:
                raise ValueError("The uploaded file contains no data")
                
            if len(dataset.columns) == 0:
                raise ValueError("The uploaded file contains no columns")
            
            # Clean the dataset
            dataset = self._clean_dataset(dataset)
            
            logger.info(f"Successfully loaded dataset with shape: {dataset.shape}")
            return dataset
            
        except Exception as e:
            logger.error(f"Error loading dataset: {str(e)}")
            raise
    
    def _load_csv(self, uploaded_file) -> pd.DataFrame:
        """Load CSV file with various encoding attempts"""
        encodings_to_try = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        
        for encoding in encodings_to_try:
            try:
                uploaded_file.seek(0)
                dataset = pd.read_csv(uploaded_file, encoding=encoding, low_memory=False)
                logger.info(f"CSV loaded successfully with encoding: {encoding}")
                return dataset
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.error(f"Error reading CSV with encoding {encoding}: {str(e)}")
                continue
        
        raise Exception("Failed to read CSV file with any supported encoding")
    
    def _load_excel(self, uploaded_file) -> pd.DataFrame:
        """Load Excel file"""
        try:
            uploaded_file.seek(0)
            
            # Try to load the first sheet
            dataset = pd.read_excel(uploaded_file, sheet_name=0, engine='openpyxl')
            logger.info("Excel file loaded successfully")
            return dataset
            
        except Exception as e:
            logger.error(f"Error reading Excel file: {str(e)}")
            raise Exception(f"Failed to read Excel file: {str(e)}")
    
    def _clean_dataset(self, dataset: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the dataset by handling common issues
        
        Args:
            dataset: Raw dataset
            
        Returns:
            pd.DataFrame: Cleaned dataset
        """
        try:
            # Remove completely empty rows and columns
            dataset = dataset.dropna(how='all').dropna(axis=1, how='all')
            
            # Clean column names - remove special characters and spaces
            dataset.columns = dataset.columns.astype(str)
            dataset.columns = [self._clean_column_name(col) for col in dataset.columns]
            
            # Handle duplicate column names
            dataset.columns = self._handle_duplicate_columns(dataset.columns)
            
            # Basic data type optimization
            dataset = self._optimize_datatypes(dataset)
            
            logger.info(f"Dataset cleaned successfully. Final shape: {dataset.shape}")
            return dataset
            
        except Exception as e:
            logger.error(f"Error cleaning dataset: {str(e)}")
            return dataset  # Return original dataset if cleaning fails
    
    def _clean_column_name(self, column_name: str) -> str:
        """Clean individual column name"""
        # Convert to string and strip whitespace
        clean_name = str(column_name).strip()
        
        # Replace common problematic characters
        replacements = {
            '\n': '_',
            '\r': '_',
            '\t': '_',
            ' ': '_',
            '-': '_',
            '.': '_',
            '(': '',
            ')': '',
            '[': '',
            ']': '',
            '{': '',
            '}': '',
            '/': '_',
            '\\': '_'
        }
        
        for old, new in replacements.items():
            clean_name = clean_name.replace(old, new)
        
        # Remove multiple consecutive underscores
        while '__' in clean_name:
            clean_name = clean_name.replace('__', '_')
        
        # Remove leading/trailing underscores
        clean_name = clean_name.strip('_')
        
        # Ensure name is not empty
        if not clean_name or clean_name.isdigit():
            clean_name = f"Column_{column_name}"
        
        return clean_name
    
    def _handle_duplicate_columns(self, columns) -> List[str]:
        """Handle duplicate column names by adding suffixes"""
        seen = {}
        result = []
        
        for col in columns:
            if col in seen:
                seen[col] += 1
                result.append(f"{col}_{seen[col]}")
            else:
                seen[col] = 0
                result.append(col)
        
        return result
    
    def _optimize_datatypes(self, dataset: pd.DataFrame) -> pd.DataFrame:
        """Optimize data types to reduce memory usage"""
        try:
            # Convert object columns that are actually numeric
            for col in dataset.select_dtypes(include=['object']).columns:
                # Try to convert to numeric
                numeric_series = pd.to_numeric(dataset[col], errors='coerce')
                if not numeric_series.isna().all():
                    non_null_ratio = (len(numeric_series) - numeric_series.isna().sum()) / len(numeric_series)
                    if non_null_ratio > 0.8:  # If 80% of values are numeric
                        dataset[col] = numeric_series
            
            # Optimize integer columns
            for col in dataset.select_dtypes(include=['int64']).columns:
                col_min = dataset[col].min()
                col_max = dataset[col].max()
                
                if col_min >= -128 and col_max <= 127:
                    dataset[col] = dataset[col].astype('int8')
                elif col_min >= -32768 and col_max <= 32767:
                    dataset[col] = dataset[col].astype('int16')
                elif col_min >= -2147483648 and col_max <= 2147483647:
                    dataset[col] = dataset[col].astype('int32')
            
            # Optimize float columns
            for col in dataset.select_dtypes(include=['float64']).columns:
                dataset[col] = pd.to_numeric(dataset[col], downcast='float')
            
            return dataset
            
        except Exception as e:
            logger.warning(f"Error optimizing data types: {str(e)}")
            return dataset
    
    def get_column_info(self, dataset: pd.DataFrame) -> pd.DataFrame:
        """
        Get detailed information about dataset columns
        
        Args:
            dataset: Input dataset
            
        Returns:
            pd.DataFrame: Column information summary
        """
        try:
            info_data = []
            
            for col in dataset.columns:
                col_data = dataset[col]
                
                info_row = {
                    'Column': col,
                    'Data_Type': str(col_data.dtype),
                    'Non_Null_Count': col_data.count(),
                    'Null_Count': col_data.isnull().sum(),
                    'Null_Percentage': f"{(col_data.isnull().sum() / len(col_data) * 100):.2f}%",
                    'Unique_Values': col_data.nunique(),
                    'Memory_Usage_KB': f"{col_data.memory_usage(deep=True) / 1024:.2f}",
                }
                
                # Add type-specific information
                if pd.api.types.is_numeric_dtype(col_data):
                    info_row.update({
                        'Min_Value': col_data.min(),
                        'Max_Value': col_data.max(),
                        'Mean_Value': f"{col_data.mean():.2f}" if not col_data.mean() != col_data.mean() else "N/A",
                        'Sample_Values': str(col_data.dropna().head(3).tolist())
                    })
                else:
                    info_row.update({
                        'Min_Value': 'N/A',
                        'Max_Value': 'N/A', 
                        'Mean_Value': 'N/A',
                        'Sample_Values': str(col_data.dropna().head(3).tolist())
                    })
                
                info_data.append(info_row)
            
            return pd.DataFrame(info_data)
            
        except Exception as e:
            logger.error(f"Error getting column info: {str(e)}")
            return pd.DataFrame()
    
    def get_data_summary(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """
        Get comprehensive data summary for AI analysis
        
        Args:
            dataset: Input dataset
            
        Returns:
            Dict[str, Any]: Comprehensive data summary
        """
        try:
            summary = {
                'basic_info': {
                    'rows': int(dataset.shape[0]),
                    'columns': int(dataset.shape[1]),
                    'memory_usage_mb': float(dataset.memory_usage(deep=True).sum() / 1024 / 1024),
                    'missing_values_total': int(dataset.isnull().sum().sum()),
                    'missing_values_percentage': float(dataset.isnull().sum().sum() / dataset.size * 100)
                },
                'column_types': {
                    'numeric': list(dataset.select_dtypes(include=[np.number]).columns),
                    'categorical': list(dataset.select_dtypes(include=['object', 'category']).columns),
                    'datetime': list(dataset.select_dtypes(include=['datetime64']).columns)
                },
                'data_quality': {
                    'columns_with_nulls': list(dataset.columns[dataset.isnull().any()]),
                    'duplicate_rows': int(dataset.duplicated().sum()),
                    'columns_all_unique': list(dataset.columns[dataset.nunique() == len(dataset)]),
                    'columns_single_value': list(dataset.columns[dataset.nunique() == 1])
                }
            }
            
            # Add statistical information for numeric columns
            numeric_cols = dataset.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                summary['numeric_stats'] = {}
                for col in numeric_cols:
                    summary['numeric_stats'][col] = {
                        'min': float(dataset[col].min()) if not pd.isna(dataset[col].min()) else None,
                        'max': float(dataset[col].max()) if not pd.isna(dataset[col].max()) else None,
                        'mean': float(dataset[col].mean()) if not pd.isna(dataset[col].mean()) else None,
                        'std': float(dataset[col].std()) if not pd.isna(dataset[col].std()) else None,
                        'unique_count': int(dataset[col].nunique())
                    }
            
            # Add categorical information
            categorical_cols = dataset.select_dtypes(include=['object', 'category']).columns
            if len(categorical_cols) > 0:
                summary['categorical_stats'] = {}
                for col in categorical_cols[:10]:  # Limit to first 10 categorical columns
                    top_values = dataset[col].value_counts().head(5)
                    summary['categorical_stats'][col] = {
                        'unique_count': int(dataset[col].nunique()),
                        'top_values': dict(top_values),
                        'most_frequent': str(dataset[col].mode().iloc[0]) if len(dataset[col].mode()) > 0 else None
                    }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating data summary: {str(e)}")
            return {'error': f"Failed to generate summary: {str(e)}"}
    
    def detect_relationships(self, dataset: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Detect potential relationships between columns
        
        Args:
            dataset: Input dataset
            
        Returns:
            List[Dict[str, Any]]: List of potential relationships
        """
        try:
            relationships = []
            
            # Look for potential foreign key relationships
            for col1 in dataset.columns:
                for col2 in dataset.columns:
                    if col1 != col2:
                        # Check if col1 values are subset of col2 values (potential FK relationship)
                        col1_unique = set(dataset[col1].dropna().unique())
                        col2_unique = set(dataset[col2].dropna().unique())
                        
                        if len(col1_unique) > 0 and len(col2_unique) > 0:
                            overlap = len(col1_unique.intersection(col2_unique))
                            overlap_ratio = overlap / len(col1_unique)
                            
                            if overlap_ratio > 0.8:  # 80% overlap
                                relationships.append({
                                    'from_column': col1,
                                    'to_column': col2,
                                    'relationship_type': 'potential_foreign_key',
                                    'confidence': overlap_ratio,
                                    'overlap_count': overlap
                                })
            
            # Look for hierarchical relationships (e.g., Year -> Month -> Day)
            date_columns = dataset.select_dtypes(include=['datetime64']).columns
            for col in date_columns:
                relationships.append({
                    'column': col,
                    'relationship_type': 'datetime_hierarchy',
                    'suggested_hierarchy': ['Year', 'Quarter', 'Month', 'Day']
                })
            
            return relationships[:20]  # Limit to top 20 relationships
            
        except Exception as e:
            logger.error(f"Error detecting relationships: {str(e)}")
            return []
