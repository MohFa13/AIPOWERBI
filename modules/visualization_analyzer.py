"""
Visualization Analyzer Module

Analyzes datasets to provide AI-powered visualization recommendations
and insights for Power BI dashboard generation.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VisualizationAnalyzer:
    """
    Analyzes data to recommend optimal visualizations using AI and rule-based approaches
    """
    
    def __init__(self, ai_models=None):
        """
        Initialize the visualization analyzer
        
        Args:
            ai_models: AI models instance for enhanced analysis
        """
        self.ai_models = ai_models
        self.viz_type_mapping = self._initialize_viz_mappings()
        
    def _initialize_viz_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Initialize visualization type mappings and rules"""
        return {
            'kpi_card': {
                'description': 'Key Performance Indicator cards for important metrics',
                'data_requirements': ['numeric'],
                'max_metrics': 6,
                'best_for': ['single_values', 'totals', 'averages']
            },
            'line_chart': {
                'description': 'Line charts for showing trends over time',
                'data_requirements': ['datetime', 'numeric'],
                'best_for': ['time_series', 'trends', 'continuous_data']
            },
            'bar_chart': {
                'description': 'Bar charts for comparing categories',
                'data_requirements': ['categorical', 'numeric'],
                'max_categories': 20,
                'best_for': ['comparisons', 'rankings', 'categorical_data']
            },
            'pie_chart': {
                'description': 'Pie charts for showing proportions',
                'data_requirements': ['categorical', 'numeric'],
                'max_categories': 8,
                'best_for': ['parts_of_whole', 'percentages']
            },
            'scatter_plot': {
                'description': 'Scatter plots for showing relationships',
                'data_requirements': ['numeric', 'numeric'],
                'best_for': ['correlations', 'relationships', 'outliers']
            },
            'histogram': {
                'description': 'Histograms for showing distributions',
                'data_requirements': ['numeric'],
                'best_for': ['distributions', 'frequency', 'data_patterns']
            },
            'heatmap': {
                'description': 'Heatmaps for showing correlations',
                'data_requirements': ['numeric_matrix'],
                'best_for': ['correlations', 'patterns', 'comparisons']
            },
            'table': {
                'description': 'Tables for detailed data viewing',
                'data_requirements': ['any'],
                'best_for': ['detailed_data', 'lookup', 'reference']
            },
            'map': {
                'description': 'Geographic visualizations',
                'data_requirements': ['geographic', 'numeric'],
                'best_for': ['location_data', 'regional_analysis']
            }
        }
    
    def analyze_dataset(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """
        Perform comprehensive dataset analysis for visualization recommendations
        
        Args:
            dataset: Input dataset to analyze
            
        Returns:
            Dict[str, Any]: Complete analysis results
        """
        try:
            logger.info(f"Starting dataset analysis for {dataset.shape}")
            
            # Basic data profiling
            basic_profile = self._profile_dataset(dataset)
            
            # Column analysis
            column_analysis = self._analyze_columns(dataset)
            
            # Data quality assessment
            quality_assessment = self._assess_data_quality(dataset)
            
            # Pattern detection
            patterns = self._detect_patterns(dataset, column_analysis)
            
            # Generate visualization recommendations
            viz_recommendations = self._generate_viz_recommendations(dataset, column_analysis, patterns)
            
            # Get AI insights if available
            ai_insights = self._get_ai_insights(dataset, basic_profile) if self.ai_models and self.ai_models.is_available() else {}
            
            # Compile comprehensive analysis
            analysis_results = {
                'summary': self._generate_summary(basic_profile, column_analysis, patterns),
                'basic_profile': basic_profile,
                'column_analysis': column_analysis,
                'data_quality': quality_assessment,
                'detected_patterns': patterns,
                'viz_recommendations': viz_recommendations,
                'ai_insights': ai_insights,
                'data_types': self._categorize_data_types(column_analysis),
                'key_stats': self._extract_key_stats(basic_profile, column_analysis)
            }
            
            logger.info("Dataset analysis completed successfully")
            return analysis_results
            
        except Exception as e:
            logger.error(f"Error in dataset analysis: {e}")
            return {'error': f"Analysis failed: {str(e)}"}
    
    def _profile_dataset(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """Basic dataset profiling"""
        try:
            return {
                'shape': {
                    'rows': int(dataset.shape[0]),
                    'columns': int(dataset.shape[1])
                },
                'memory_usage': {
                    'total_mb': float(dataset.memory_usage(deep=True).sum() / 1024 / 1024),
                    'per_column_kb': {col: float(dataset[col].memory_usage(deep=True) / 1024) 
                                    for col in dataset.columns}
                },
                'missing_data': {
                    'total_missing': int(dataset.isnull().sum().sum()),
                    'missing_percentage': float(dataset.isnull().sum().sum() / dataset.size * 100),
                    'columns_with_missing': list(dataset.columns[dataset.isnull().any()]),
                    'missing_by_column': {col: int(dataset[col].isnull().sum()) 
                                        for col in dataset.columns if dataset[col].isnull().any()}
                },
                'duplicates': {
                    'duplicate_rows': int(dataset.duplicated().sum()),
                    'duplicate_percentage': float(dataset.duplicated().sum() / len(dataset) * 100)
                }
            }
        except Exception as e:
            logger.error(f"Error in dataset profiling: {e}")
            return {}
    
    def _analyze_columns(self, dataset: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Analyze individual columns"""
        column_analysis = {}
        
        for col in dataset.columns:
            try:
                col_data = dataset[col]
                analysis = {
                    'name': col,
                    'dtype': str(col_data.dtype),
                    'pandas_type': self._get_pandas_type_category(col_data.dtype),
                    'unique_count': int(col_data.nunique()),
                    'unique_ratio': float(col_data.nunique() / len(col_data)) if len(col_data) > 0 else 0,
                    'null_count': int(col_data.isnull().sum()),
                    'null_ratio': float(col_data.isnull().sum() / len(col_data)) if len(col_data) > 0 else 0,
                    'inferred_type': self._infer_column_type(col_data),
                    'statistics': self._get_column_statistics(col_data),
                    'sample_values': self._get_sample_values(col_data),
                    'potential_uses': self._suggest_column_uses(col_data)
                }
                
                column_analysis[col] = analysis
                
            except Exception as e:
                logger.warning(f"Error analyzing column {col}: {e}")
                column_analysis[col] = {'error': str(e)}
        
        return column_analysis
    
    def _get_pandas_type_category(self, dtype) -> str:
        """Categorize pandas data type"""
        if pd.api.types.is_numeric_dtype(dtype):
            return 'numeric'
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            return 'datetime'
        elif pd.api.types.is_bool_dtype(dtype):
            return 'boolean'
        elif pd.api.types.is_categorical_dtype(dtype):
            return 'categorical'
        else:
            return 'object'
    
    def _infer_column_type(self, col_data: pd.Series) -> str:
        """Infer the semantic type of a column"""
        col_name_lower = col_data.name.lower() if col_data.name else ""
        
        # Check for specific patterns in column names
        if any(keyword in col_name_lower for keyword in ['id', 'key', 'identifier']):
            return 'identifier'
        elif any(keyword in col_name_lower for keyword in ['date', 'time', 'timestamp']):
            return 'temporal'
        elif any(keyword in col_name_lower for keyword in ['country', 'state', 'city', 'region', 'location']):
            return 'geographic'
        elif any(keyword in col_name_lower for keyword in ['email', 'phone', 'address']):
            return 'contact_info'
        elif any(keyword in col_name_lower for keyword in ['price', 'cost', 'amount', 'revenue', 'sales']):
            return 'monetary'
        elif any(keyword in col_name_lower for keyword in ['percent', 'rate', 'ratio']):
            return 'percentage'
        
        # Check data characteristics
        if pd.api.types.is_numeric_dtype(col_data):
            if col_data.nunique() == 2 and set(col_data.dropna().unique()).issubset({0, 1}):
                return 'binary'
            elif col_data.nunique() / len(col_data) < 0.05:
                return 'categorical_numeric'
            else:
                return 'continuous_numeric'
        
        elif pd.api.types.is_datetime64_any_dtype(col_data):
            return 'datetime'
        
        else:  # Object type
            if col_data.nunique() / len(col_data) < 0.1:
                return 'categorical'
            elif col_data.nunique() == len(col_data.dropna()):
                return 'unique_identifier'
            else:
                return 'text'
    
    def _get_column_statistics(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistical summary for a column"""
        stats = {
            'count': int(col_data.count()),
            'unique_count': int(col_data.nunique())
        }
        
        if pd.api.types.is_numeric_dtype(col_data):
            try:
                stats.update({
                    'mean': float(col_data.mean()) if not pd.isna(col_data.mean()) else None,
                    'median': float(col_data.median()) if not pd.isna(col_data.median()) else None,
                    'std': float(col_data.std()) if not pd.isna(col_data.std()) else None,
                    'min': float(col_data.min()) if not pd.isna(col_data.min()) else None,
                    'max': float(col_data.max()) if not pd.isna(col_data.max()) else None,
                    'q25': float(col_data.quantile(0.25)) if not pd.isna(col_data.quantile(0.25)) else None,
                    'q75': float(col_data.quantile(0.75)) if not pd.isna(col_data.quantile(0.75)) else None
                })
            except:
                pass
        
        elif pd.api.types.is_datetime64_any_dtype(col_data):
            try:
                stats.update({
                    'min_date': str(col_data.min()),
                    'max_date': str(col_data.max()),
                    'date_range_days': (col_data.max() - col_data.min()).days if col_data.max() != col_data.min() else 0
                })
            except:
                pass
        
        else:  # Categorical/text data
            try:
                value_counts = col_data.value_counts()
                stats.update({
                    'most_frequent': str(value_counts.index[0]) if len(value_counts) > 0 else None,
                    'most_frequent_count': int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                    'top_values': dict(value_counts.head(5))
                })
            except:
                pass
        
        return stats
    
    def _get_sample_values(self, col_data: pd.Series, n: int = 5) -> List[str]:
        """Get sample values from column"""
        try:
            sample = col_data.dropna().head(n).tolist()
            return [str(val) for val in sample]
        except:
            return []
    
    def _suggest_column_uses(self, col_data: pd.Series) -> List[str]:
        """Suggest potential uses for a column in visualizations"""
        uses = []
        inferred_type = self._infer_column_type(col_data)
        
        if inferred_type in ['continuous_numeric', 'monetary']:
            uses.extend(['measure', 'y_axis', 'value', 'aggregation'])
        elif inferred_type in ['categorical', 'categorical_numeric']:
            uses.extend(['dimension', 'x_axis', 'grouping', 'filter'])
        elif inferred_type == 'datetime':
            uses.extend(['time_axis', 'filter', 'grouping', 'trend_analysis'])
        elif inferred_type == 'geographic':
            uses.extend(['map_visualization', 'filter', 'grouping'])
        elif inferred_type in ['identifier', 'unique_identifier']:
            uses.extend(['detail', 'tooltip', 'drill_down'])
        elif inferred_type == 'binary':
            uses.extend(['filter', 'conditional_formatting', 'grouping'])
        
        return uses
    
    def _assess_data_quality(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """Assess overall data quality"""
        try:
            quality_score = 100.0
            issues = []
            recommendations = []
            
            # Missing data penalty
            missing_ratio = dataset.isnull().sum().sum() / dataset.size
            if missing_ratio > 0.05:  # More than 5% missing
                quality_score -= min(missing_ratio * 100, 30)
                issues.append(f"High missing data ratio: {missing_ratio:.2%}")
                recommendations.append("Consider data imputation or explicit missing data handling")
            
            # Duplicate data penalty
            duplicate_ratio = dataset.duplicated().sum() / len(dataset)
            if duplicate_ratio > 0.01:  # More than 1% duplicates
                quality_score -= min(duplicate_ratio * 50, 15)
                issues.append(f"Duplicate rows detected: {duplicate_ratio:.2%}")
                recommendations.append("Remove or investigate duplicate records")
            
            # Check for columns with single values (no variation)
            single_value_cols = [col for col in dataset.columns if dataset[col].nunique() <= 1]
            if single_value_cols:
                quality_score -= min(len(single_value_cols) * 5, 20)
                issues.append(f"Columns with no variation: {single_value_cols}")
                recommendations.append("Consider removing columns with no variation")
            
            # Check for high cardinality categorical columns
            high_cardinality_cols = []
            for col in dataset.select_dtypes(include=['object']).columns:
                if dataset[col].nunique() > len(dataset) * 0.8:
                    high_cardinality_cols.append(col)
            
            if high_cardinality_cols:
                quality_score -= min(len(high_cardinality_cols) * 3, 10)
                issues.append(f"High cardinality categorical columns: {high_cardinality_cols}")
                recommendations.append("Consider grouping or binning high-cardinality categories")
            
            return {
                'quality_score': max(quality_score, 0),
                'issues': issues,
                'recommendations': recommendations,
                'assessment_date': pd.Timestamp.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in data quality assessment: {e}")
            return {'quality_score': 0, 'error': str(e)}
    
    def _detect_patterns(self, dataset: pd.DataFrame, column_analysis: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Detect patterns in the dataset"""
        patterns = {
            'temporal_patterns': [],
            'categorical_patterns': [],
            'numeric_patterns': [],
            'relationship_patterns': [],
            'anomaly_patterns': []
        }
        
        try:
            # Temporal patterns
            datetime_cols = [col for col, analysis in column_analysis.items() 
                           if analysis.get('pandas_type') == 'datetime']
            if datetime_cols:
                patterns['temporal_patterns'].append(f"Time series data available in {len(datetime_cols)} columns")
                patterns['temporal_patterns'].append("Suitable for trend analysis and time-based filtering")
            
            # Categorical patterns
            categorical_cols = [col for col, analysis in column_analysis.items() 
                              if analysis.get('inferred_type') in ['categorical', 'categorical_numeric']]
            if categorical_cols:
                patterns['categorical_patterns'].append(f"Categorical data in {len(categorical_cols)} columns")
                high_cardinality = [col for col in categorical_cols 
                                  if column_analysis[col].get('unique_count', 0) > 20]
                if high_cardinality:
                    patterns['categorical_patterns'].append(f"High cardinality categories: {high_cardinality}")
            
            # Numeric patterns
            numeric_cols = [col for col, analysis in column_analysis.items() 
                          if analysis.get('pandas_type') == 'numeric']
            if numeric_cols:
                patterns['numeric_patterns'].append(f"Numeric data in {len(numeric_cols)} columns")
                
                # Check for potential correlations
                if len(numeric_cols) > 1:
                    try:
                        corr_matrix = dataset[numeric_cols].corr()
                        high_corr = []
                        for i in range(len(corr_matrix.columns)):
                            for j in range(i+1, len(corr_matrix.columns)):
                                corr_val = corr_matrix.iloc[i, j]
                                if abs(corr_val) > 0.7:
                                    high_corr.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
                        
                        if high_corr:
                            patterns['relationship_patterns'].append(f"Strong correlations detected: {len(high_corr)} pairs")
                    except:
                        pass
            
            # Geographic patterns
            geographic_cols = [col for col, analysis in column_analysis.items() 
                             if analysis.get('inferred_type') == 'geographic']
            if geographic_cols:
                patterns['relationship_patterns'].append(f"Geographic data available: {geographic_cols}")
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error detecting patterns: {e}")
            return patterns
    
    def _generate_viz_recommendations(self, dataset: pd.DataFrame, 
                                    column_analysis: Dict[str, Dict[str, Any]], 
                                    patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate visualization recommendations"""
        recommendations = []
        
        try:
            # Get column types
            numeric_cols = [col for col, analysis in column_analysis.items() 
                          if analysis.get('pandas_type') == 'numeric']
            categorical_cols = [col for col, analysis in column_analysis.items() 
                              if analysis.get('inferred_type') in ['categorical', 'categorical_numeric']]
            datetime_cols = [col for col, analysis in column_analysis.items() 
                           if analysis.get('pandas_type') == 'datetime']
            geographic_cols = [col for col, analysis in column_analysis.items() 
                             if analysis.get('inferred_type') == 'geographic']
            
            # 1. KPI Cards for key metrics
            if numeric_cols:
                key_metrics = numeric_cols[:4]  # Top 4 numeric columns
                recommendations.append({
                    'title': 'Key Performance Indicators',
                    'type': 'KPI Cards',
                    'columns': key_metrics,
                    'reasoning': 'Display important numeric metrics prominently for quick insights',
                    'priority': 'High',
                    'confidence': 0.9,
                    'chart_config': {
                        'show_trend': True if datetime_cols else False,
                        'format_as_currency': any('price' in col.lower() or 'cost' in col.lower() or 'revenue' in col.lower() for col in key_metrics)
                    }
                })
            
            # 2. Time series analysis
            if datetime_cols and numeric_cols:
                recommendations.append({
                    'title': 'Trend Analysis Over Time',
                    'type': 'Line Chart',
                    'columns': [datetime_cols[0], numeric_cols[0]],
                    'reasoning': 'Visualize trends and patterns in data over time',
                    'priority': 'High',
                    'confidence': 0.85,
                    'chart_config': {
                        'time_column': datetime_cols[0],
                        'value_column': numeric_cols[0],
                        'show_data_points': len(dataset) < 100
                    }
                })
            
            # 3. Categorical comparison
            if categorical_cols and numeric_cols:
                # Choose categorical column with reasonable cardinality
                suitable_cat_col = None
                for col in categorical_cols:
                    unique_count = column_analysis[col].get('unique_count', 0)
                    if 2 <= unique_count <= 15:
                        suitable_cat_col = col
                        break
                
                if suitable_cat_col:
                    recommendations.append({
                        'title': 'Category Performance Comparison',
                        'type': 'Bar Chart',
                        'columns': [suitable_cat_col, numeric_cols[0]],
                        'reasoning': f'Compare {numeric_cols[0]} across different {suitable_cat_col} categories',
                        'priority': 'High',
                        'confidence': 0.8,
                        'chart_config': {
                            'category_column': suitable_cat_col,
                            'value_column': numeric_cols[0],
                            'sort_by': 'value'
                        }
                    })
            
            # 4. Distribution analysis
            if len(numeric_cols) >= 1:
                recommendations.append({
                    'title': 'Data Distribution Analysis',
                    'type': 'Histogram',
                    'columns': [numeric_cols[0]],
                    'reasoning': f'Understand the distribution and frequency of {numeric_cols[0]} values',
                    'priority': 'Medium',
                    'confidence': 0.7,
                    'chart_config': {
                        'bins': 20,
                        'show_mean_line': True,
                        'show_median_line': True
                    }
                })
            
            # 5. Part-to-whole analysis (Pie chart)
            if categorical_cols and numeric_cols:
                low_cardinality_cat = None
                for col in categorical_cols:
                    unique_count = column_analysis[col].get('unique_count', 0)
                    if 2 <= unique_count <= 8:  # Good for pie charts
                        low_cardinality_cat = col
                        break
                
                if low_cardinality_cat:
                    recommendations.append({
                        'title': 'Proportion Analysis',
                        'type': 'Pie Chart',
                        'columns': [low_cardinality_cat, numeric_cols[0]],
                        'reasoning': f'Show how {numeric_cols[0]} is distributed across {low_cardinality_cat}',
                        'priority': 'Medium',
                        'confidence': 0.6,
                        'chart_config': {
                            'show_percentages': True,
                            'max_slices': 8
                        }
                    })
            
            # 6. Correlation analysis
            if len(numeric_cols) >= 2:
                recommendations.append({
                    'title': 'Relationship Analysis',
                    'type': 'Scatter Plot',
                    'columns': numeric_cols[:2],
                    'reasoning': f'Explore the relationship between {numeric_cols[0]} and {numeric_cols[1]}',
                    'priority': 'Medium',
                    'confidence': 0.65,
                    'chart_config': {
                        'x_axis': numeric_cols[0],
                        'y_axis': numeric_cols[1],
                        'show_trend_line': True
                    }
                })
            
            # 7. Geographic analysis
            if geographic_cols and numeric_cols:
                recommendations.append({
                    'title': 'Geographic Performance',
                    'type': 'Map',
                    'columns': [geographic_cols[0], numeric_cols[0]],
                    'reasoning': f'Visualize {numeric_cols[0]} performance across different {geographic_cols[0]}',
                    'priority': 'Medium',
                    'confidence': 0.75,
                    'chart_config': {
                        'location_column': geographic_cols[0],
                        'value_column': numeric_cols[0],
                        'map_type': 'choropleth'
                    }
                })
            
            # 8. Detailed data table
            important_cols = (numeric_cols[:3] + categorical_cols[:3] + datetime_cols[:1])[:6]
            if important_cols:
                recommendations.append({
                    'title': 'Detailed Data View',
                    'type': 'Table',
                    'columns': important_cols,
                    'reasoning': 'Provide detailed view of key data columns for reference and drilling down',
                    'priority': 'Low',
                    'confidence': 0.5,
                    'chart_config': {
                        'page_size': 25,
                        'sortable': True,
                        'filterable': True
                    }
                })
            
            # Sort by priority and confidence
            priority_order = {'High': 3, 'Medium': 2, 'Low': 1}
            recommendations.sort(key=lambda x: (priority_order.get(x['priority'], 0), x['confidence']), reverse=True)
            
            return recommendations[:8]  # Limit to top 8 recommendations
            
        except Exception as e:
            logger.error(f"Error generating visualization recommendations: {e}")
            return []
    
    def _get_ai_insights(self, dataset: pd.DataFrame, basic_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-powered insights"""
        try:
            if self.ai_models and self.ai_models.is_available():
                data_summary = {
                    'basic_info': basic_profile,
                    'column_types': {
                        'numeric': list(dataset.select_dtypes(include=['number']).columns),
                        'categorical': list(dataset.select_dtypes(include=['object', 'category']).columns),
                        'datetime': list(dataset.select_dtypes(include=['datetime64']).columns)
                    }
                }
                
                ai_analysis = self.ai_models.analyze_data_patterns(data_summary)
                return ai_analysis
            else:
                return {'message': 'AI models not available'}
                
        except Exception as e:
            logger.error(f"Error getting AI insights: {e}")
            return {'error': str(e)}
    
    def _categorize_data_types(self, column_analysis: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
        """Categorize data types for summary"""
        type_mapping = {}
        for col, analysis in column_analysis.items():
            inferred_type = analysis.get('inferred_type', 'unknown')
            type_mapping[col] = inferred_type
        return type_mapping
    
    def _extract_key_stats(self, basic_profile: Dict[str, Any], 
                          column_analysis: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Extract key statistics for summary"""
        try:
            numeric_cols = [col for col, analysis in column_analysis.items() 
                          if analysis.get('pandas_type') == 'numeric']
            categorical_cols = [col for col, analysis in column_analysis.items() 
                              if analysis.get('inferred_type') in ['categorical', 'categorical_numeric']]
            
            return {
                'Total Rows': basic_profile.get('shape', {}).get('rows', 0),
                'Total Columns': basic_profile.get('shape', {}).get('columns', 0),
                'Numeric Columns': len(numeric_cols),
                'Categorical Columns': len(categorical_cols),
                'Missing Data %': f"{basic_profile.get('missing_data', {}).get('missing_percentage', 0):.1f}%",
                'Memory Usage (MB)': f"{basic_profile.get('memory_usage', {}).get('total_mb', 0):.2f}"
            }
        except:
            return {}
    
    def _generate_summary(self, basic_profile: Dict[str, Any], 
                         column_analysis: Dict[str, Dict[str, Any]], 
                         patterns: Dict[str, Any]) -> str:
        """Generate a human-readable summary of the analysis"""
        try:
            shape = basic_profile.get('shape', {})
            rows = shape.get('rows', 0)
            cols = shape.get('columns', 0)
            
            numeric_cols = len([col for col, analysis in column_analysis.items() 
                              if analysis.get('pandas_type') == 'numeric'])
            categorical_cols = len([col for col, analysis in column_analysis.items() 
                                  if analysis.get('inferred_type') in ['categorical', 'categorical_numeric']])
            datetime_cols = len([col for col, analysis in column_analysis.items() 
                               if analysis.get('pandas_type') == 'datetime'])
            
            missing_pct = basic_profile.get('missing_data', {}).get('missing_percentage', 0)
            
            summary_parts = [
                f"Dataset contains {rows:,} rows and {cols} columns.",
                f"Data composition: {numeric_cols} numeric, {categorical_cols} categorical, and {datetime_cols} date columns."
            ]
            
            if missing_pct > 5:
                summary_parts.append(f"Data quality note: {missing_pct:.1f}% missing values detected.")
            
            if datetime_cols > 0:
                summary_parts.append("Time-series analysis opportunities available.")
            
            if categorical_cols > 0 and numeric_cols > 0:
                summary_parts.append("Good structure for comparative and trend analysis.")
            
            if len(patterns.get('relationship_patterns', [])) > 0:
                summary_parts.append("Relationship patterns detected suitable for correlation analysis.")
            
            return " ".join(summary_parts)
            
        except Exception as e:
            return f"Dataset analysis completed with {basic_profile.get('shape', {}).get('rows', 0)} rows and {basic_profile.get('shape', {}).get('columns', 0)} columns."
