# AI-Powered Power BI Dashboard Generator

## Overview

This is a Streamlit-based web application that automatically generates Power BI dashboards using AI-powered analysis. The system analyzes uploaded datasets (CSV or Excel), uses machine learning models to recommend optimal visualizations, and generates Power BI template (.pbit) and Power BI (.pbix) files with complete data models, measures, and formatted visualizations.

The application leverages AI models for intelligent dashboard design, a recursive reasoning agent for multi-step design processing, and rule-based visualization analysis to create professional Power BI dashboards tailored to user requirements.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for web interface
- **State Management**: Streamlit session state for managing user data, uploaded files, analysis results, and generated dashboard configurations
- **User Flow**: Multi-step process including data upload → AI analysis → design customization → template generation → file download

### Backend Architecture
- **Modular Design**: Separation of concerns with distinct modules for data processing, AI inference, template generation, visualization analysis, and agent-based reasoning
- **Processing Pipeline**: 
  1. Data ingestion and validation via DataProcessor
  2. AI-powered analysis using transformers-based models (with fallback mechanisms)
  3. Recursive agent (TinyRecursiveAgent) for design pattern matching and recommendation
  4. Visualization rules engine for chart type selection
  5. Power BI template generation with proper JSON structure

### Core Components

**Data Processing Layer** (`modules/data_processor.py`):
- Handles CSV and Excel file uploads with 200MB size limit
- Performs data validation, type inference, and statistical analysis
- Generates dataset summaries for AI consumption

**AI Models Layer** (`modules/ai_models.py`):
- Primary model: microsoft/DialoGPT-small for text generation
- Fallback model: distilbert-base-uncased
- Includes graceful degradation when models cannot be loaded (rule-based fallback)
- Uses PyTorch and HuggingFace Transformers when available

**Visualization Analysis** (`modules/visualization_analyzer.py`):
- Rule-based engine for mapping data types to visualization types (KPI cards, line charts, bar charts, etc.)
- Considers data characteristics (temporal, categorical, numeric) for optimal chart selection
- AI-enhanced recommendations when models are available

**Recursive Reasoning Agent** (`modules/tiny_recursive_agent.py`):
- Multi-step reasoning for dashboard design decisions
- Pattern matching against design templates (executive, operational, analytical, sales)
- Processes user preferences and dataset characteristics to generate structured design specifications

**Power BI Generation** (`modules/pbit_generator.py`):
- Generates valid Power BI Template (.pbit) and Power BI (.pbix) files
- Creates proper JSON structure following Power BI schema version 2.126.927.0
- Includes data models, relationships, measures, and report layouts
- Uses zipfile to package required components (DataModel, Report Layout, Metadata)

### Design Patterns

**Template-Based Generation**: Base Power BI template (`templates/powerbi_template.json`) provides schema structure for consistent file generation

**Graceful Degradation**: AI models have fallback mechanisms to ensure the application works even without GPU/ML dependencies

**Stateful Processing**: Session state maintains user progress through multi-step workflow, allowing for iterative refinement

**Error Handling**: Comprehensive logging and exception handling across all modules to provide meaningful user feedback

## External Dependencies

### AI/ML Libraries
- **PyTorch**: Deep learning framework for model inference
- **Transformers (HuggingFace)**: Pre-trained language models for text generation and analysis
- **Primary Models**: microsoft/DialoGPT-small, distilbert-base-uncased (fallback)

### Data Processing
- **Pandas**: Dataset loading, manipulation, and analysis
- **NumPy**: Numerical computations and statistical operations

### File Handling
- **zipfile**: Creating Power BI template archives (.pbit, .pbix)
- **json**: Template parsing and Power BI schema generation
- **base64**: File encoding for downloads
- **tempfile**: Temporary file operations during generation

### Web Framework
- **Streamlit**: Primary web application framework for UI and state management

### Utilities
- **logging**: Application-wide logging and error tracking
- **pathlib**: Cross-platform file path operations

### File Format Support
- **Input**: CSV, Excel (.xlsx, .xls)
- **Output**: Power BI Template (.pbit), Power BI (.pbix), JSON

### Power BI Integration
- **Schema Version**: 2.126.927.0 (Power BI Desktop compatibility)
- **Data Model**: DirectQuery and Import mode support
- **Components**: Tables, columns, measures, relationships, visualizations, themes