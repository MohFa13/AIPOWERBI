"""
PBIT Generator Module

Generates Power BI Template (.pbit) and Power BI (.pbix) files with proper structure,
data models, visualizations, and formatting based on AI analysis.
"""

import json
import zipfile
import io
import base64
import uuid
from typing import Dict, List, Any, Optional
import pandas as pd
import logging
from pathlib import Path
import tempfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PBITGenerator:
    """
    Generates Power BI template files with data models and visualizations
    """
    
    def __init__(self):
        """Initialize the PBIT generator"""
        self.template_version = "2.126.927.0"  # Power BI Desktop version
        self.layout_template = self._load_layout_template()
        
    def _load_layout_template(self) -> Dict[str, Any]:
        """Load the basic layout template structure"""
        return {
            "version": self.template_version,
            "dataModel": {
                "tables": [],
                "relationships": [],
                "measures": [],
                "annotations": []
            },
            "reportLayout": {
                "pages": [],
                "theme": {},
                "settings": {}
            },
            "dataTransformation": {
                "queries": [],
                "dataSources": []
            }
        }
    
    def generate_pbit(self, 
                     dataset: pd.DataFrame,
                     data_analysis: Optional[Dict[str, Any]] = None,
                     design_prompt: str = "",
                     design_analysis: Optional[Dict[str, Any]] = None,
                     color_scheme: str = "Blue",
                     include_kpis: bool = True,
                     include_filters: bool = True) -> bytes:
        """
        Generate a complete PBIT file
        
        Args:
            dataset: The source dataset
            data_analysis: AI analysis results
            design_prompt: User's design requirements
            design_analysis: Processed design analysis
            color_scheme: Color scheme for the dashboard
            include_kpis: Whether to include KPI cards
            include_filters: Whether to include interactive filters
            
        Returns:
            bytes: Complete PBIT file as bytes
        """
        try:
            logger.info("Starting PBIT generation...")
            
            # Create the complete report structure
            report_structure = self._create_report_structure(
                dataset=dataset,
                data_analysis=data_analysis,
                design_prompt=design_prompt,
                design_analysis=design_analysis,
                color_scheme=color_scheme,
                include_kpis=include_kpis,
                include_filters=include_filters
            )
            
            # Generate the PBIT file
            pbit_content = self._create_pbit_archive(report_structure)
            
            logger.info("PBIT generation completed successfully")
            return pbit_content
            
        except Exception as e:
            logger.error(f"Error generating PBIT: {e}")
            raise
    
    def _create_report_structure(self, **kwargs) -> Dict[str, Any]:
        """Create the complete report structure"""
        dataset = kwargs.get('dataset')
        data_analysis = kwargs.get('data_analysis', {})
        design_analysis = kwargs.get('design_analysis', {})
        color_scheme = kwargs.get('color_scheme', 'Blue')
        include_kpis = kwargs.get('include_kpis', True)
        include_filters = kwargs.get('include_filters', True)
        
        # Create data model
        data_model = self._create_data_model(dataset, data_analysis)
        
        # Create visualizations
        visualizations = self._create_visualizations(dataset, data_analysis, include_kpis, include_filters)
        
        # Create report pages
        pages = self._create_report_pages(visualizations, color_scheme)
        
        # Create theme
        theme = self._create_theme(color_scheme)
        
        return {
            "version": self.template_version,
            "dataModel": data_model,
            "reportLayout": {
                "pages": pages,
                "theme": theme,
                "settings": self._get_report_settings()
            },
            "dataTransformation": self._create_data_transformation(dataset)
        }
    
    def _create_data_model(self, dataset: pd.DataFrame, data_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Create the data model structure"""
        try:
            # Create table definition
            table_def = {
                "name": "MainTable",
                "columns": self._create_column_definitions(dataset),
                "partitions": [{
                    "name": "MainTable",
                    "source": {
                        "type": "csv",
                        "settings": {
                            "csvDelimiter": ",",
                            "encoding": "utf8"
                        }
                    }
                }],
                "measures": self._create_measures(dataset)
            }
            
            return {
                "tables": [table_def],
                "relationships": [],
                "measures": [],
                "annotations": [
                    {
                        "name": "ClientCompatibilityLevel",
                        "value": "700"
                    }
                ],
                "culture": "en-US",
                "cultures": [{
                    "name": "en-US",
                    "linguisticMetadata": {}
                }]
            }
            
        except Exception as e:
            logger.error(f"Error creating data model: {e}")
            return {"tables": [], "relationships": [], "measures": []}
    
    def _create_column_definitions(self, dataset: pd.DataFrame) -> List[Dict[str, Any]]:
        """Create column definitions for the data model"""
        columns = []
        
        for col_name, dtype in dataset.dtypes.items():
            col_def = {
                "name": str(col_name),
                "dataType": self._map_pandas_to_powerbi_type(dtype),
                "sourceColumn": str(col_name),
                "displayName": str(col_name).replace('_', ' ').title(),
                "summarizeBy": "none"
            }
            
            # Set appropriate summarization for numeric columns
            if pd.api.types.is_numeric_dtype(dtype):
                col_def["summarizeBy"] = "sum"
                col_def["formatString"] = self._get_format_string(dtype)
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                col_def["dataType"] = "dateTime"
                col_def["formatString"] = "m/d/yyyy"
            
            columns.append(col_def)
        
        return columns
    
    def _map_pandas_to_powerbi_type(self, dtype) -> str:
        """Map pandas data types to Power BI data types"""
        if pd.api.types.is_integer_dtype(dtype):
            return "int64"
        elif pd.api.types.is_float_dtype(dtype):
            return "double"
        elif pd.api.types.is_bool_dtype(dtype):
            return "boolean"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            return "dateTime"
        else:
            return "string"
    
    def _get_format_string(self, dtype) -> str:
        """Get appropriate format string for numeric types"""
        if pd.api.types.is_integer_dtype(dtype):
            return "#,0"
        else:
            return "#,0.00"
    
    def _create_measures(self, dataset: pd.DataFrame) -> List[Dict[str, Any]]:
        """Create DAX measures for the data model"""
        measures = []
        
        # Create measures for numeric columns
        numeric_cols = dataset.select_dtypes(include=['number']).columns
        
        for col in numeric_cols[:5]:  # Limit to first 5 numeric columns
            # Total measure
            measures.append({
                "name": f"Total {col.replace('_', ' ')}",
                "expression": f"SUM(MainTable[{col}])",
                "displayName": f"Total {col.replace('_', ' ').title()}",
                "formatString": "#,0.00"
            })
            
            # Average measure
            measures.append({
                "name": f"Average {col.replace('_', ' ')}",
                "expression": f"AVERAGE(MainTable[{col}])",
                "displayName": f"Average {col.replace('_', ' ').title()}",
                "formatString": "#,0.00"
            })
        
        # Count measure
        measures.append({
            "name": "Total Records",
            "expression": "COUNTROWS(MainTable)",
            "displayName": "Total Records",
            "formatString": "#,0"
        })
        
        return measures
    
    def _create_visualizations(self, dataset: pd.DataFrame, data_analysis: Dict[str, Any], 
                             include_kpis: bool, include_filters: bool) -> List[Dict[str, Any]]:
        """Create visualization definitions"""
        visualizations = []
        
        numeric_cols = list(dataset.select_dtypes(include=['number']).columns)
        categorical_cols = list(dataset.select_dtypes(include=['object', 'category']).columns)
        datetime_cols = list(dataset.select_dtypes(include=['datetime64']).columns)
        
        # KPI Cards
        if include_kpis and numeric_cols:
            for i, col in enumerate(numeric_cols[:4]):  # Max 4 KPI cards
                visualizations.append(self._create_kpi_card(col, i))
        
        # Main chart - Line chart for time series or bar chart for categories
        if datetime_cols and numeric_cols:
            visualizations.append(self._create_line_chart(datetime_cols[0], numeric_cols[0], "MainChart"))
        elif categorical_cols and numeric_cols:
            visualizations.append(self._create_bar_chart(categorical_cols[0], numeric_cols[0], "MainChart"))
        
        # Secondary visualizations
        if len(categorical_cols) > 1 and numeric_cols:
            visualizations.append(self._create_pie_chart(categorical_cols[0], numeric_cols[0], "PieChart"))
        
        if len(numeric_cols) > 1:
            visualizations.append(self._create_table(dataset.columns[:6], "DataTable"))
        
        # Filters
        if include_filters:
            if categorical_cols:
                visualizations.append(self._create_slicer(categorical_cols[0], "CategoryFilter"))
            if datetime_cols:
                visualizations.append(self._create_date_slicer(datetime_cols[0], "DateFilter"))
        
        return visualizations
    
    def _create_kpi_card(self, column: str, index: int) -> Dict[str, Any]:
        """Create a KPI card visualization"""
        x_position = 20 + (index * 200)  # Distribute horizontally
        
        return {
            "visualType": "card",
            "name": f"KPI_{column}",
            "position": {
                "x": x_position,
                "y": 20,
                "width": 180,
                "height": 120
            },
            "query": {
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": column
                    }
                }]
            },
            "settings": {
                "general": {
                    "formatString": "#,0.00"
                },
                "categoryLabels": {
                    "show": True,
                    "fontSize": 12
                },
                "labels": {
                    "labelDisplayUnits": 0,
                    "labelPrecision": 2
                }
            }
        }
    
    def _create_line_chart(self, x_column: str, y_column: str, name: str) -> Dict[str, Any]:
        """Create a line chart visualization"""
        return {
            "visualType": "lineChart",
            "name": name,
            "position": {
                "x": 40,
                "y": 160,
                "width": 600,
                "height": 300
            },
            "query": {
                "Category": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": x_column
                    }
                }],
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": y_column
                    }
                }]
            },
            "settings": {
                "categoryAxis": {
                    "show": True,
                    "axisScale": "linear",
                    "start": None,
                    "end": None
                },
                "valueAxis": {
                    "show": True,
                    "axisScale": "linear"
                },
                "legend": {
                    "show": True,
                    "position": "Right"
                }
            }
        }
    
    def _create_bar_chart(self, x_column: str, y_column: str, name: str) -> Dict[str, Any]:
        """Create a bar chart visualization"""
        return {
            "visualType": "columnChart",
            "name": name,
            "position": {
                "x": 40,
                "y": 160,
                "width": 600,
                "height": 300
            },
            "query": {
                "Category": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": x_column
                    }
                }],
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": y_column
                    }
                }]
            },
            "settings": {
                "categoryAxis": {
                    "show": True,
                    "axisScale": "linear"
                },
                "valueAxis": {
                    "show": True,
                    "axisScale": "linear"
                },
                "dataColors": {
                    "diverging": False
                }
            }
        }
    
    def _create_pie_chart(self, category_column: str, value_column: str, name: str) -> Dict[str, Any]:
        """Create a pie chart visualization"""
        return {
            "visualType": "pieChart",
            "name": name,
            "position": {
                "x": 680,
                "y": 160,
                "width": 300,
                "height": 300
            },
            "query": {
                "Category": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": category_column
                    }
                }],
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": value_column
                    }
                }]
            },
            "settings": {
                "legend": {
                    "show": True,
                    "position": "Right"
                },
                "dataLabels": {
                    "show": True,
                    "labelStyle": "category"
                }
            }
        }
    
    def _create_table(self, columns: List[str], name: str) -> Dict[str, Any]:
        """Create a table visualization"""
        values = []
        for col in columns[:6]:  # Limit to 6 columns
            values.append({
                "Column": {
                    "Expression": {
                        "SourceRef": {"Source": "MainTable"}
                    },
                    "Property": col
                }
            })
        
        return {
            "visualType": "table",
            "name": name,
            "position": {
                "x": 40,
                "y": 480,
                "width": 940,
                "height": 200
            },
            "query": {
                "Values": values
            },
            "settings": {
                "general": {
                    "autoSizeColumnWidth": True
                },
                "grid": {
                    "gridVertical": True,
                    "gridHorizontal": True
                }
            }
        }
    
    def _create_slicer(self, column: str, name: str) -> Dict[str, Any]:
        """Create a slicer filter"""
        return {
            "visualType": "slicer",
            "name": name,
            "position": {
                "x": 1000,
                "y": 20,
                "width": 180,
                "height": 200
            },
            "query": {
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": column
                    }
                }]
            },
            "settings": {
                "general": {
                    "orientation": 1
                },
                "header": {
                    "show": True,
                    "fontColor": "#000000"
                }
            }
        }
    
    def _create_date_slicer(self, column: str, name: str) -> Dict[str, Any]:
        """Create a date range slicer"""
        return {
            "visualType": "dateRange",
            "name": name,
            "position": {
                "x": 1000,
                "y": 240,
                "width": 180,
                "height": 100
            },
            "query": {
                "Values": [{
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Source": "MainTable"}
                        },
                        "Property": column
                    }
                }]
            },
            "settings": {
                "general": {
                    "filter": {
                        "type": "dateRange"
                    }
                }
            }
        }
    
    def _create_report_pages(self, visualizations: List[Dict[str, Any]], color_scheme: str) -> List[Dict[str, Any]]:
        """Create report pages with visualizations"""
        page = {
            "id": str(uuid.uuid4()),
            "name": "Dashboard",
            "displayName": "AI Generated Dashboard",
            "width": 1280,
            "height": 720,
            "background": {
                "color": "#FFFFFF",
                "transparency": 0
            },
            "visualContainers": []
        }
        
        # Add visualizations to page
        for i, viz in enumerate(visualizations):
            container = {
                "x": viz["position"]["x"],
                "y": viz["position"]["y"],
                "width": viz["position"]["width"],
                "height": viz["position"]["height"],
                "config": json.dumps({
                    "singleVisual": {
                        "visualType": viz["visualType"],
                        "projections": viz["query"],
                        "prototypeQuery": viz["query"]
                    }
                })
            }
            page["visualContainers"].append(container)
        
        return [page]
    
    def _create_theme(self, color_scheme: str) -> Dict[str, Any]:
        """Create theme based on color scheme"""
        color_schemes = {
            "Blue": {
                "primary": "#1f77b4",
                "secondary": "#aec7e8", 
                "accent": "#ff7f0e",
                "background": "#ffffff"
            },
            "Green": {
                "primary": "#2ca02c",
                "secondary": "#98df8a",
                "accent": "#d62728", 
                "background": "#ffffff"
            },
            "Red": {
                "primary": "#d62728",
                "secondary": "#ff9896",
                "accent": "#2ca02c",
                "background": "#ffffff"
            },
            "Purple": {
                "primary": "#9467bd",
                "secondary": "#c5b0d5",
                "accent": "#ff7f0e",
                "background": "#ffffff"
            }
        }
        
        scheme = color_schemes.get(color_scheme, color_schemes["Blue"])
        
        return {
            "name": f"{color_scheme} Theme",
            "dataColors": [
                scheme["primary"],
                scheme["secondary"], 
                scheme["accent"],
                "#8c564b", "#e377c2", "#7f7f7f",
                "#bcbd22", "#17becf"
            ],
            "background": scheme["background"],
            "foreground": "#000000",
            "tableAccent": scheme["primary"]
        }
    
    def _get_report_settings(self) -> Dict[str, Any]:
        """Get default report settings"""
        return {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": 1,
            "useNewFilterPane": True,
            "useCrossFilterPane": True,
            "useModernVisualHeader": True
        }
    
    def _create_data_transformation(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """Create Power Query data transformation"""
        return {
            "queries": [{
                "name": "MainTable",
                "steps": [
                    {
                        "name": "Source",
                        "expression": 'Csv.Document(Web.Contents("data.csv"),[Delimiter=",", Columns=' + str(len(dataset.columns)) + ', Encoding=65001, QuoteStyle=QuoteStyle.None])'
                    },
                    {
                        "name": "PromotedHeaders",
                        "expression": 'Table.PromoteHeaders(Source, [PromoteAllScalars=true])'
                    },
                    {
                        "name": "ChangedType",
                        "expression": self._generate_type_change_expression(dataset)
                    }
                ]
            }],
            "dataSources": [{
                "name": "data.csv",
                "connectionDetails": {
                    "protocol": "csv",
                    "address": {
                        "url": "data.csv"
                    }
                }
            }]
        }
    
    def _generate_type_change_expression(self, dataset: pd.DataFrame) -> str:
        """Generate Power Query type change expression"""
        type_changes = []
        
        for col, dtype in dataset.dtypes.items():
            if pd.api.types.is_integer_dtype(dtype):
                type_changes.append(f'{{"{col}", Int64.Type}}')
            elif pd.api.types.is_float_dtype(dtype):
                type_changes.append(f'{{"{col}", type number}}')
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                type_changes.append(f'{{"{col}", type datetime}}')
            elif pd.api.types.is_bool_dtype(dtype):
                type_changes.append(f'{{"{col}", type logical}}')
            else:
                type_changes.append(f'{{"{col}", type text}}')
        
        return f'Table.TransformColumnTypes(PromotedHeaders,{{{",".join(type_changes)}}})'
    
    def _create_pbit_archive(self, report_structure: Dict[str, Any]) -> bytes:
        """Create the PBIT file as a ZIP archive"""
        try:
            buffer = io.BytesIO()
            
            with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add the main report layout
                layout_json = json.dumps(report_structure, indent=2, ensure_ascii=False)
                zip_file.writestr('Report/Layout', layout_json)
                
                # Add metadata
                metadata = {
                    "version": self.template_version,
                    "createdDateTime": "2024-01-01T00:00:00.000Z",
                    "modifiedDateTime": "2024-01-01T00:00:00.000Z"
                }
                zip_file.writestr('Metadata', json.dumps(metadata))
                
                # Add settings
                settings = {
                    "version": "1.0"
                }
                zip_file.writestr('Settings', json.dumps(settings))
                
                # Add DiagramState (required by Power BI)
                diagram_state = {
                    "version": "1.1",
                    "nodes": [],
                    "relationships": []
                }
                zip_file.writestr('DiagramState', json.dumps(diagram_state))
                
                # Add Version file
                zip_file.writestr('Version', self.template_version)
            
            buffer.seek(0)
            return buffer.read()
            
        except Exception as e:
            logger.error(f"Error creating PBIT archive: {e}")
            raise
    
    def create_pbix_from_pbit(self, pbit_content: bytes, dataset: pd.DataFrame) -> bytes:
        """
        Create PBIX file from PBIT template and dataset
        
        Args:
            pbit_content: PBIT file content
            dataset: Source dataset
            
        Returns:
            bytes: PBIX file content
        """
        try:
            logger.info("Creating PBIX file from PBIT template...")
            
            # Create a temporary file buffer for the PBIX
            buffer = io.BytesIO()
            
            with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as pbix_zip:
                # First, copy all content from PBIT
                pbit_buffer = io.BytesIO(pbit_content)
                with zipfile.ZipFile(pbit_buffer, 'r') as pbit_zip:
                    for item in pbit_zip.infolist():
                        data = pbit_zip.read(item.filename)
                        pbix_zip.writestr(item, data)
                
                # Add the actual data as CSV
                csv_data = dataset.to_csv(index=False)
                pbix_zip.writestr('Data/data.csv', csv_data)
                
                # Add data model definition
                data_model = self._create_embedded_data_model(dataset)
                pbix_zip.writestr('DataModel/model.json', json.dumps(data_model, indent=2))
            
            buffer.seek(0)
            logger.info("PBIX file created successfully")
            return buffer.read()
            
        except Exception as e:
            logger.error(f"Error creating PBIX: {e}")
            raise
    
    def _create_embedded_data_model(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """Create embedded data model for PBIX"""
        return {
            "name": "Model",
            "tables": [{
                "name": "MainTable",
                "columns": [
                    {
                        "name": col,
                        "dataType": self._map_pandas_to_powerbi_type(dtype),
                        "sourceColumn": col
                    }
                    for col, dtype in dataset.dtypes.items()
                ],
                "partitions": [{
                    "name": "MainTable",
                    "source": {
                        "type": "csv",
                        "path": "data.csv"
                    }
                }]
            }],
            "relationships": [],
            "culture": "en-US"
        }
