import streamlit as st
import pandas as pd
import numpy as np
import os
import tempfile
import zipfile
import json
from pathlib import Path
import traceback
import io
import base64

# Import custom modules with error handling
try:
    from modules.data_processor import DataProcessor
    from modules.ai_models import AIModels
    from modules.pbit_generator import PBITGenerator
    from modules.visualization_analyzer import VisualizationAnalyzer
    from modules.tiny_recursive_agent import TinyRecursiveAgent
    from utils.file_utils import FileUtils
except ImportError as e:
    st.error(f"Failed to import required modules: {str(e)}")
    st.stop()

# Initialize session state
def initialize_session_state():
    """Initialize all session state variables"""
    defaults = {
        'data_uploaded': False,
        'dataset': None,
        'data_analysis': None,
        'ai_models_loaded': False,
        'design_prompt': '',
        'color_scheme': 'Blue',
        'dashboard_type': 'Executive Summary',
        'include_kpis': True,
        'include_filters': True,
        'design_analysis': {},
        'pbit_content': None,
        'pbix_content': None,
        'ai_models': None,
        'tiny_agent': None,
        'processing_error': None
    }
    
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

def main():
    """Main application function"""
    st.set_page_config(
        page_title="AI Power BI Dashboard Generator",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize session state
    initialize_session_state()

    # Main header
    st.title("🤖 AI-Powered Power BI Dashboard Generator")
    st.markdown("Generate Power BI templates from text prompts and datasets using AI agents")

    # Display any processing errors
    if st.session_state.processing_error:
        st.error(f"Processing Error: {st.session_state.processing_error}")
        if st.button("Clear Error"):
            st.session_state.processing_error = None
            st.rerun()

    # Sidebar for navigation
    with st.sidebar:
        st.header("🧭 Navigation")
        page = st.radio(
            "Choose a step:",
            ["📁 Upload Dataset", "🔍 Data Analysis", "🤖 AI Analysis", "📝 Design Prompt", "🎨 Generate Dashboard"],
            key="navigation_radio"
        )
        
        # Display status indicators
        st.subheader("📊 Status")
        st.write(f"Dataset: {'✅' if st.session_state.data_uploaded else '❌'}")
        st.write(f"AI Models: {'✅' if st.session_state.ai_models_loaded else '❌'}")
        st.write(f"Design Prompt: {'✅' if st.session_state.design_prompt else '❌'}")

    # Initialize AI components with error handling
    if not st.session_state.ai_models_loaded:
        with st.spinner("Loading AI models..."):
            try:
                st.session_state.ai_models = AIModels()
                st.session_state.tiny_agent = TinyRecursiveAgent()
                
                # Check if AI models are actually available or in fallback mode
                if st.session_state.ai_models and st.session_state.ai_models.is_available():
                    st.session_state.ai_models_loaded = True
                    st.success("✅ AI models loaded successfully! Using advanced AI-powered analysis.")
                else:
                    st.session_state.ai_models_loaded = False
                    st.info("ℹ️ AI models are running in fallback mode (rule-based). All features will work with intelligent rule-based analysis.")
            except Exception as e:
                st.warning(f"⚠️ AI models failed to load: {str(e)}")
                st.info("The application will continue with rule-based analysis.")
                # Create fallback objects
                st.session_state.ai_models = None
                st.session_state.tiny_agent = None
                st.session_state.ai_models_loaded = False

    # Route to appropriate page
    if page == "📁 Upload Dataset":
        upload_dataset_page()
    elif page == "🔍 Data Analysis":
        data_analysis_page()
    elif page == "🤖 AI Analysis":
        ai_analysis_page()
    elif page == "📝 Design Prompt":
        design_prompt_page()
    elif page == "🎨 Generate Dashboard":
        generate_dashboard_page()

def upload_dataset_page():
    """Dataset upload and preview page"""
    st.header("📁 Dataset Upload")
    st.markdown("Upload your dataset to begin creating AI-powered Power BI dashboards")

    uploaded_file = st.file_uploader(
        "Choose a dataset file",
        type=['csv', 'xlsx', 'xls'],
        help="Upload CSV or Excel files for analysis. Maximum file size: 200MB"
    )

    if uploaded_file is not None:
        try:
            # Show file details
            file_details = {
                "Filename": uploaded_file.name,
                "File size": f"{uploaded_file.size / 1024 / 1024:.2f} MB",
                "File type": uploaded_file.type
            }
            
            with st.expander("📋 File Details"):
                for key, value in file_details.items():
                    st.write(f"**{key}:** {value}")

            # Process the uploaded file
            data_processor = DataProcessor()

            with st.spinner("Processing dataset..."):
                dataset = data_processor.load_dataset(uploaded_file)
                st.session_state.dataset = dataset
                st.session_state.data_uploaded = True

            st.success(f"Dataset uploaded successfully! Shape: {dataset.shape}")

            # Display dataset preview
            st.subheader("📊 Dataset Preview")
            
            # Show first few rows
            preview_rows = st.slider("Number of rows to preview", 5, 50, 10)
            st.dataframe(dataset.head(preview_rows), use_container_width=True)

            # Display basic statistics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Rows", f"{dataset.shape[0]:,}")
            with col2:
                st.metric("Columns", dataset.shape[1])
            with col3:
                memory_mb = dataset.memory_usage(deep=True).sum() / 1024 / 1024
                st.metric("Memory", f"{memory_mb:.2f} MB")
            with col4:
                missing_values = dataset.isnull().sum().sum()
                st.metric("Missing Values", f"{missing_values:,}")

        except Exception as e:
            st.error(f"Error processing dataset: {str(e)}")
            st.session_state.processing_error = str(e)
            with st.expander("🔍 Error Details"):
                st.code(traceback.format_exc())

def data_analysis_page():
    """Basic data analysis page"""
    st.header("🔍 Data Analysis")
    
    if not st.session_state.data_uploaded:
        st.warning("Please upload a dataset first.")
        return

    dataset = st.session_state.dataset
    
    # Basic data info
    st.subheader("📋 Dataset Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Data Types:**")
        dtype_df = pd.DataFrame({
            'Column': dataset.dtypes.index,
            'Data Type': dataset.dtypes.values,
            'Non-Null Count': dataset.count().values,
            'Null Count': dataset.isnull().sum().values
        })
        st.dataframe(dtype_df, use_container_width=True)
    
    with col2:
        st.write("**Statistical Summary:**")
        try:
            numeric_cols = dataset.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                st.dataframe(dataset[numeric_cols].describe(), use_container_width=True)
            else:
                st.info("No numeric columns found for statistical summary.")
        except Exception as e:
            st.error(f"Error generating statistics: {str(e)}")

    # Column analysis
    st.subheader("📊 Column Analysis")
    
    selected_column = st.selectbox("Select column to analyze", dataset.columns)
    
    if selected_column:
        col_data = dataset[selected_column]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Unique Values", col_data.nunique())
        with col2:
            st.metric("Missing Values", col_data.isnull().sum())
        with col3:
            if pd.api.types.is_numeric_dtype(col_data):
                st.metric("Mean", f"{col_data.mean():.2f}")
            else:
                st.metric("Most Frequent", col_data.mode().iloc[0] if not col_data.mode().empty else "N/A")
        
        # Show value distribution for categorical data
        if col_data.nunique() < 50:
            st.write("**Value Distribution:**")
            value_counts = col_data.value_counts().head(20)
            st.bar_chart(value_counts)

def ai_analysis_page():
    """AI-powered data analysis page"""
    st.header("🤖 AI-Powered Data Analysis")

    if not st.session_state.data_uploaded:
        st.warning("Please upload a dataset first.")
        return

    if not st.session_state.ai_models_loaded:
        st.warning("AI models are not available. Please check your configuration.")
        return

    if st.button("🚀 Run AI Analysis", type="primary"):
        try:
            with st.spinner("Running AI analysis on your dataset..."):
                analyzer = VisualizationAnalyzer(st.session_state.ai_models)
                
                # Perform comprehensive data analysis
                analysis_results = analyzer.analyze_dataset(st.session_state.dataset)
                st.session_state.data_analysis = analysis_results

            st.success("AI analysis completed!")

            # Display analysis results
            st.subheader("📊 AI Analysis Results")

            # Data summary
            if 'summary' in analysis_results:
                st.write("**Dataset Summary:**")
                st.info(analysis_results['summary'])

            # Data insights
            col1, col2 = st.columns(2)

            with col1:
                if 'data_types' in analysis_results:
                    st.write("**Detected Data Patterns:**")
                    for col, pattern in analysis_results['data_types'].items():
                        st.write(f"• **{col}:** {pattern}")

            with col2:
                if 'key_stats' in analysis_results:
                    st.write("**Key Statistics:**")
                    for stat, value in analysis_results['key_stats'].items():
                        st.write(f"• **{stat}:** {value}")

            # Visualization recommendations
            if 'viz_recommendations' in analysis_results:
                st.subheader("🎨 AI Visualization Recommendations")
                recommendations = analysis_results['viz_recommendations']

                for i, rec in enumerate(recommendations):
                    with st.expander(f"📈 Recommendation {i+1}: {rec.get('title', 'Visualization')}"):
                        st.write(f"**Visualization Type:** {rec.get('type', 'Unknown')}")
                        st.write(f"**Recommended Columns:** {', '.join(rec.get('columns', []))}")
                        st.write(f"**AI Reasoning:** {rec.get('reasoning', 'No reasoning provided')}")
                        st.write(f"**Priority Level:** {rec.get('priority', 'Medium')}")

        except Exception as e:
            st.error(f"Error during AI analysis: {str(e)}")
            st.session_state.processing_error = str(e)
            with st.expander("🔍 Error Details"):
                st.code(traceback.format_exc())

    # Display existing analysis if available
    if st.session_state.data_analysis:
        st.subheader("📋 Previous Analysis Results")
        with st.expander("View detailed analysis data"):
            st.json(st.session_state.data_analysis)

def design_prompt_page():
    """Dashboard design prompt page"""
    st.header("📝 Design Your Dashboard")

    if not st.session_state.data_uploaded:
        st.warning("Please upload a dataset first.")
        return

    st.markdown("Describe your desired dashboard design and visualizations in natural language.")

    # Design prompt input
    design_prompt = st.text_area(
        "Dashboard Design Prompt",
        value=st.session_state.design_prompt,
        placeholder="Example: Create a sales dashboard with monthly trends, top products by revenue, and regional performance comparison. Use blue color scheme and include KPI cards for total sales, growth rate, and profit margin.",
        height=150,
        help="Describe what you want your dashboard to look like and what insights you want to highlight."
    )

    # Additional design options
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎨 Design Preferences")
        color_scheme = st.selectbox(
            "Color Scheme",
            ["Blue", "Green", "Red", "Purple", "Orange", "Teal", "Custom"],
            index=0 if st.session_state.color_scheme == "Blue" else ["Blue", "Green", "Red", "Purple", "Orange", "Teal", "Custom"].index(st.session_state.color_scheme) if st.session_state.color_scheme in ["Blue", "Green", "Red", "Purple", "Orange", "Teal", "Custom"] else 0
        )

        dashboard_type = st.selectbox(
            "Dashboard Type",
            ["Executive Summary", "Operational", "Analytical", "Financial", "Sales", "Marketing", "Custom"],
            index=0 if st.session_state.dashboard_type == "Executive Summary" else ["Executive Summary", "Operational", "Analytical", "Financial", "Sales", "Marketing", "Custom"].index(st.session_state.dashboard_type) if st.session_state.dashboard_type in ["Executive Summary", "Operational", "Analytical", "Financial", "Sales", "Marketing", "Custom"] else 0
        )

    with col2:
        st.subheader("🔧 Dashboard Features")
        include_kpis = st.checkbox("Include KPI Cards", value=st.session_state.include_kpis)
        include_filters = st.checkbox("Include Interactive Filters", value=st.session_state.include_filters)
        include_drill_down = st.checkbox("Enable Drill-down Capabilities", value=True)
        responsive_design = st.checkbox("Mobile-Responsive Layout", value=True)

    # Update session state
    st.session_state.design_prompt = design_prompt
    st.session_state.color_scheme = color_scheme
    st.session_state.dashboard_type = dashboard_type
    st.session_state.include_kpis = include_kpis
    st.session_state.include_filters = include_filters

    if design_prompt and st.button("🧠 Process Design Requirements", type="primary"):
        if not st.session_state.ai_models_loaded:
            st.warning("AI models are not available for design processing.")
            return
            
        try:
            with st.spinner("Processing design requirements with AI..."):
                # Use TinyRecursive agent for multi-step reasoning
                agent_response = st.session_state.tiny_agent.process_design_request(
                    design_prompt,
                    st.session_state.dataset,
                    st.session_state.data_analysis
                )

                st.session_state.design_analysis = agent_response

            st.success("Design requirements processed successfully!")

            # Display agent analysis
            st.subheader("🧠 AI Design Analysis")
            
            if 'interpretation' in agent_response:
                st.write("**Design Interpretation:**")
                st.info(agent_response['interpretation'])

            if 'layout' in agent_response:
                st.write("**Recommended Layout:**")
                layout = agent_response['layout']
                for section, details in layout.items():
                    st.write(f"• **{section}:** {details}")

            if 'suggested_visuals' in agent_response:
                st.write("**Suggested Visualizations:**")
                for visual in agent_response['suggested_visuals']:
                    st.write(f"• {visual}")

        except Exception as e:
            st.error(f"Error processing design requirements: {str(e)}")
            st.session_state.processing_error = str(e)

def generate_dashboard_page():
    """Dashboard generation page"""
    st.header("🎨 Generate Power BI Dashboard")

    if not st.session_state.data_uploaded:
        st.warning("Please upload a dataset first.")
        return

    if not st.session_state.design_prompt:
        st.warning("Please provide a design prompt first.")
        return

    # Show generation summary
    st.subheader("📋 Generation Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Dataset Information:**")
        st.write(f"• Rows: {st.session_state.dataset.shape[0]:,}")
        st.write(f"• Columns: {st.session_state.dataset.shape[1]}")
        st.write(f"• File size: {st.session_state.dataset.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
    
    with col2:
        st.write("**Design Preferences:**")
        st.write(f"• Color scheme: {st.session_state.color_scheme}")
        st.write(f"• Dashboard type: {st.session_state.dashboard_type}")
        st.write(f"• KPI cards: {'Yes' if st.session_state.include_kpis else 'No'}")
        st.write(f"• Interactive filters: {'Yes' if st.session_state.include_filters else 'No'}")

    # Generation buttons
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📄 Generate PBIT Template", type="primary", use_container_width=True):
            generate_pbit_template()
    
    with col2:
        if st.button("📊 Generate PBIX with Data", type="secondary", use_container_width=True):
            generate_pbix_file()

    # Display download buttons if files are ready
    if st.session_state.pbit_content:
        st.success("PBIT template ready for download!")
        st.download_button(
            label="📥 Download PBIT Template",
            data=st.session_state.pbit_content,
            file_name=f"ai_dashboard_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pbit",
            mime="application/octet-stream",
            use_container_width=True
        )

    if st.session_state.pbix_content:
        st.success("PBIX file ready for download!")
        st.download_button(
            label="📥 Download PBIX File",
            data=st.session_state.pbix_content,
            file_name=f"ai_dashboard_with_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pbix",
            mime="application/octet-stream",
            use_container_width=True
        )

def generate_pbit_template():
    """Generate PBIT template"""
    try:
        with st.spinner("Generating Power BI template..."):
            # Initialize PBIT generator
            pbit_generator = PBITGenerator()

            # Generate the PBIT file
            pbit_content = pbit_generator.generate_pbit(
                dataset=st.session_state.dataset,
                data_analysis=st.session_state.data_analysis,
                design_prompt=st.session_state.design_prompt,
                design_analysis=st.session_state.design_analysis,
                color_scheme=st.session_state.color_scheme,
                include_kpis=st.session_state.include_kpis,
                include_filters=st.session_state.include_filters
            )

            st.session_state.pbit_content = pbit_content

        st.success("PBIT template generated successfully!")

        # Display generation details
        st.subheader("✅ Generated Components")
        components = [
            "📊 Data model schema with table relationships",
            "🎨 Visualization layouts based on AI recommendations", 
            "🔄 Power Query transformations for data processing",
            "🎭 Custom color themes and formatting",
            "📈 KPI cards and metrics" if st.session_state.include_kpis else None,
            "🔍 Interactive filters and slicers" if st.session_state.include_filters else None
        ]
        
        for component in components:
            if component:
                st.write(f"• {component}")

    except Exception as e:
        st.error(f"Error generating PBIT template: {str(e)}")
        st.session_state.processing_error = str(e)

def generate_pbix_file():
    """Generate PBIX file with data"""
    if not st.session_state.pbit_content:
        st.warning("Please generate a PBIT template first.")
        return
        
    try:
        with st.spinner("Creating PBIX file with your data..."):
            pbit_generator = PBITGenerator()
            
            pbix_content = pbit_generator.create_pbix_from_pbit(
                st.session_state.pbit_content,
                st.session_state.dataset
            )

            st.session_state.pbix_content = pbix_content

        st.success("PBIX file generated successfully!")

    except Exception as e:
        st.error(f"Error generating PBIX: {str(e)}")
        st.session_state.processing_error = str(e)

if __name__ == "__main__":
    main()
