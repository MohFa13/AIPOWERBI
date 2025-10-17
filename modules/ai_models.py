"""
AI Models Module

Manages AI model loading and inference for data analysis and visualization recommendations.
Includes fallback mechanisms for when models cannot be loaded.
"""

import os
import logging
from typing import Dict, List, Any, Optional, Union
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import torch
    import transformers
    from transformers import AutoTokenizer, AutoModel, pipeline
    TORCH_AVAILABLE = True
except ImportError as e:
    logger.warning(f"PyTorch/Transformers not available: {e}")
    TORCH_AVAILABLE = False

class AIModels:
    """
    Manages AI models for data analysis and visualization recommendations
    """
    
    def __init__(self):
        """Initialize AI models with fallback mechanisms"""
        self.models_loaded = False
        self.tokenizer = None
        self.model = None
        self.text_generator = None
        
        # Model configuration
        self.model_name = "microsoft/DialoGPT-small"  # Lightweight model for text generation
        self.fallback_model = "distilbert-base-uncased"
        
        # Try to load models
        try:
            self._load_models()
        except Exception as e:
            logger.error(f"Failed to load AI models: {e}")
            self._setup_fallback()
    
    def _load_models(self):
        """Load AI models with error handling"""
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch and Transformers are required but not available")
        
        try:
            logger.info("Loading AI models...")
            
            # Set device to CPU to avoid GPU issues
            device = "cpu"
            
            # Load text generation pipeline with small model
            self.text_generator = pipeline(
                "text-generation",
                model="gpt2",  # Use GPT-2 small as it's more reliable
                device_map=None,
                torch_dtype=torch.float32,
                max_length=512
            )
            
            logger.info("AI models loaded successfully")
            self.models_loaded = True
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise
    
    def _setup_fallback(self):
        """Setup fallback mode when models cannot be loaded"""
        logger.info("Setting up fallback mode for AI models")
        self.models_loaded = False
        self.text_generator = None
    
    def is_available(self) -> bool:
        """Check if AI models are available"""
        return self.models_loaded and self.text_generator is not None
    
    def analyze_data_patterns(self, data_summary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze data patterns using AI or rule-based fallback
        
        Args:
            data_summary: Summary of dataset characteristics
            
        Returns:
            Dict[str, Any]: Analysis results
        """
        try:
            if self.is_available():
                return self._ai_analyze_patterns(data_summary)
            else:
                return self._fallback_analyze_patterns(data_summary)
        except Exception as e:
            logger.error(f"Error in data pattern analysis: {e}")
            return self._fallback_analyze_patterns(data_summary)
    
    def _ai_analyze_patterns(self, data_summary: Dict[str, Any]) -> Dict[str, Any]:
        """AI-powered data pattern analysis"""
        try:
            # Create prompt for AI analysis
            prompt = self._create_analysis_prompt(data_summary)
            
            # Generate analysis using AI
            response = self.text_generator(
                prompt,
                max_length=200,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.text_generator.tokenizer.eos_token_id
            )
            
            ai_text = response[0]['generated_text'][len(prompt):].strip()
            
            # Parse AI response and combine with rule-based analysis
            analysis = self._parse_ai_response(ai_text)
            analysis.update(self._rule_based_analysis(data_summary))
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return self._fallback_analyze_patterns(data_summary)
    
    def _fallback_analyze_patterns(self, data_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Rule-based fallback analysis when AI is not available"""
        try:
            return self._rule_based_analysis(data_summary)
        except Exception as e:
            logger.error(f"Error in fallback analysis: {e}")
            return {'error': 'Analysis failed', 'analysis_type': 'none'}
    
    def _rule_based_analysis(self, data_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Rule-based data analysis"""
        analysis = {
            'analysis_type': 'rule_based',
            'patterns_detected': [],
            'data_insights': [],
            'recommendations': []
        }
        
        basic_info = data_summary.get('basic_info', {})
        column_types = data_summary.get('column_types', {})
        data_quality = data_summary.get('data_quality', {})
        
        # Analyze data size and complexity
        row_count = basic_info.get('rows', 0)
        col_count = basic_info.get('columns', 0)
        
        if row_count > 100000:
            analysis['patterns_detected'].append('Large dataset detected')
            analysis['recommendations'].append('Consider using sampling for visualization')
        
        if col_count > 50:
            analysis['patterns_detected'].append('High dimensionality dataset')
            analysis['recommendations'].append('Focus on key metrics and use drill-down capabilities')
        
        # Analyze data types
        numeric_cols = len(column_types.get('numeric', []))
        categorical_cols = len(column_types.get('categorical', []))
        datetime_cols = len(column_types.get('datetime', []))
        
        if numeric_cols > categorical_cols:
            analysis['patterns_detected'].append('Numeric-heavy dataset')
            analysis['data_insights'].append('Good candidate for statistical analysis and trend visualization')
        
        if categorical_cols > 10:
            analysis['patterns_detected'].append('Many categorical variables')
            analysis['recommendations'].append('Use filters and hierarchies for better navigation')
        
        if datetime_cols > 0:
            analysis['patterns_detected'].append('Time-series data available')
            analysis['data_insights'].append('Time-based analysis and trends recommended')
            analysis['recommendations'].append('Include time-based filters and trend charts')
        
        # Analyze data quality
        missing_percentage = basic_info.get('missing_values_percentage', 0)
        if missing_percentage > 10:
            analysis['patterns_detected'].append('Significant missing data')
            analysis['recommendations'].append('Address missing data in visualizations with clear indicators')
        
        duplicate_rows = data_quality.get('duplicate_rows', 0)
        if duplicate_rows > 0:
            analysis['patterns_detected'].append('Duplicate records detected')
            analysis['recommendations'].append('Consider data deduplication before analysis')
        
        return analysis
    
    def _create_analysis_prompt(self, data_summary: Dict[str, Any]) -> str:
        """Create prompt for AI analysis"""
        basic_info = data_summary.get('basic_info', {})
        column_types = data_summary.get('column_types', {})
        
        prompt = f"""Analyze this dataset:
Rows: {basic_info.get('rows', 'Unknown')}
Columns: {basic_info.get('columns', 'Unknown')}
Numeric columns: {len(column_types.get('numeric', []))}
Categorical columns: {len(column_types.get('categorical', []))}
Date columns: {len(column_types.get('datetime', []))}

Key insights about this data:"""
        
        return prompt
    
    def _parse_ai_response(self, ai_text: str) -> Dict[str, Any]:
        """Parse AI response into structured format"""
        return {
            'analysis_type': 'ai_powered',
            'ai_insights': ai_text[:500],  # Limit length
            'patterns_detected': ['AI analysis completed'],
            'recommendations': ['AI-generated recommendations applied']
        }
    
    def generate_viz_recommendations(self, data_summary: Dict[str, Any], analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate visualization recommendations
        
        Args:
            data_summary: Dataset summary
            analysis: Data analysis results
            
        Returns:
            List[Dict[str, Any]]: Visualization recommendations
        """
        try:
            if self.is_available():
                return self._ai_generate_viz_recommendations(data_summary, analysis)
            else:
                return self._fallback_generate_viz_recommendations(data_summary, analysis)
        except Exception as e:
            logger.error(f"Error generating viz recommendations: {e}")
            return self._fallback_generate_viz_recommendations(data_summary, analysis)
    
    def _ai_generate_viz_recommendations(self, data_summary: Dict[str, Any], analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """AI-powered visualization recommendations"""
        # Combine AI insights with rule-based recommendations
        rule_based_recs = self._rule_based_viz_recommendations(data_summary, analysis)
        
        # Enhance with AI if available
        try:
            for rec in rule_based_recs:
                if self.text_generator:
                    prompt = f"Explain why {rec['type']} visualization is good for {', '.join(rec['columns'][:3])} data:"
                    response = self.text_generator(
                        prompt,
                        max_length=100,
                        num_return_sequences=1,
                        temperature=0.5
                    )
                    ai_reasoning = response[0]['generated_text'][len(prompt):].strip()
                    rec['ai_reasoning'] = ai_reasoning[:200]  # Limit length
        except Exception as e:
            logger.warning(f"AI enhancement failed: {e}")
        
        return rule_based_recs
    
    def _fallback_generate_viz_recommendations(self, data_summary: Dict[str, Any], analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fallback visualization recommendations"""
        return self._rule_based_viz_recommendations(data_summary, analysis)
    
    def _rule_based_viz_recommendations(self, data_summary: Dict[str, Any], analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Rule-based visualization recommendations"""
        recommendations = []
        
        column_types = data_summary.get('column_types', {})
        numeric_cols = column_types.get('numeric', [])
        categorical_cols = column_types.get('categorical', [])
        datetime_cols = column_types.get('datetime', [])
        
        # KPI Cards for key metrics
        if numeric_cols:
            recommendations.append({
                'title': 'Key Performance Indicators',
                'type': 'KPI Cards',
                'columns': numeric_cols[:4],
                'reasoning': 'Display important metrics prominently at the top of the dashboard',
                'priority': 'High',
                'position': 'Top'
            })
        
        # Time series analysis if date columns exist
        if datetime_cols and numeric_cols:
            recommendations.append({
                'title': 'Trend Analysis',
                'type': 'Line Chart',
                'columns': [datetime_cols[0]] + numeric_cols[:2],
                'reasoning': 'Show trends over time for key metrics',
                'priority': 'High',
                'position': 'Main'
            })
        
        # Categorical breakdown
        if categorical_cols and numeric_cols:
            recommendations.append({
                'title': 'Category Performance',
                'type': 'Bar Chart',
                'columns': [categorical_cols[0], numeric_cols[0]],
                'reasoning': 'Compare performance across different categories',
                'priority': 'Medium',
                'position': 'Main'
            })
        
        # Distribution analysis for numeric data
        if len(numeric_cols) >= 2:
            recommendations.append({
                'title': 'Value Distribution',
                'type': 'Histogram',
                'columns': numeric_cols[:2],
                'reasoning': 'Understand the distribution of key numeric values',
                'priority': 'Medium',
                'position': 'Secondary'
            })
        
        # Correlation analysis
        if len(numeric_cols) >= 3:
            recommendations.append({
                'title': 'Relationship Analysis',
                'type': 'Scatter Plot',
                'columns': numeric_cols[:3],
                'reasoning': 'Explore relationships between numeric variables',
                'priority': 'Low',
                'position': 'Secondary'
            })
        
        # Geographic analysis if location columns detected
        location_keywords = ['country', 'state', 'city', 'region', 'location', 'address']
        location_cols = [col for col in categorical_cols if any(keyword in col.lower() for keyword in location_keywords)]
        
        if location_cols and numeric_cols:
            recommendations.append({
                'title': 'Geographic Analysis',
                'type': 'Map',
                'columns': [location_cols[0], numeric_cols[0]],
                'reasoning': 'Visualize data geographically to identify regional patterns',
                'priority': 'Medium',
                'position': 'Main'
            })
        
        # Ensure we have at least a few recommendations
        if len(recommendations) < 3:
            recommendations.append({
                'title': 'Data Table',
                'type': 'Table',
                'columns': list(data_summary.get('column_types', {}).get('numeric', []))[:5],
                'reasoning': 'Detailed view of the data for reference',
                'priority': 'Low',
                'position': 'Bottom'
            })
        
        return recommendations[:8]  # Limit to 8 recommendations
    
    def enhance_design_prompt(self, prompt: str, data_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance design prompt with AI insights
        
        Args:
            prompt: User's design prompt
            data_context: Context about the data
            
        Returns:
            Dict[str, Any]: Enhanced prompt analysis
        """
        try:
            if self.is_available():
                return self._ai_enhance_prompt(prompt, data_context)
            else:
                return self._fallback_enhance_prompt(prompt, data_context)
        except Exception as e:
            logger.error(f"Error enhancing prompt: {e}")
            return self._fallback_enhance_prompt(prompt, data_context)
    
    def _ai_enhance_prompt(self, prompt: str, data_context: Dict[str, Any]) -> Dict[str, Any]:
        """AI-powered prompt enhancement"""
        try:
            # Create context for AI
            context_prompt = f"""
Dashboard request: {prompt}
Available data types: {', '.join(data_context.get('column_types', {}).get('numeric', [])[:3])}

Suggest dashboard layout and components:"""
            
            response = self.text_generator(
                context_prompt,
                max_length=300,
                num_return_sequences=1,
                temperature=0.7
            )
            
            ai_suggestions = response[0]['generated_text'][len(context_prompt):].strip()
            
            # Combine with rule-based analysis
            rule_based = self._rule_based_prompt_analysis(prompt, data_context)
            rule_based['ai_suggestions'] = ai_suggestions[:300]
            
            return rule_based
            
        except Exception as e:
            logger.error(f"AI enhancement failed: {e}")
            return self._fallback_enhance_prompt(prompt, data_context)
    
    def _fallback_enhance_prompt(self, prompt: str, data_context: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback prompt enhancement"""
        return self._rule_based_prompt_analysis(prompt, data_context)
    
    def _rule_based_prompt_analysis(self, prompt: str, data_context: Dict[str, Any]) -> Dict[str, Any]:
        """Rule-based prompt analysis"""
        analysis = {
            'original_prompt': prompt,
            'detected_requirements': [],
            'suggested_components': [],
            'layout_recommendations': []
        }
        
        prompt_lower = prompt.lower()
        
        # Detect visualization types mentioned
        viz_types = {
            'chart': ['chart', 'graph', 'plot'],
            'kpi': ['kpi', 'metric', 'indicator', 'score'],
            'table': ['table', 'list', 'grid'],
            'trend': ['trend', 'time', 'over time', 'historical'],
            'comparison': ['compare', 'vs', 'versus', 'against'],
            'distribution': ['distribution', 'spread', 'histogram'],
            'geographic': ['map', 'geographic', 'region', 'location']
        }
        
        for viz_type, keywords in viz_types.items():
            if any(keyword in prompt_lower for keyword in keywords):
                analysis['detected_requirements'].append(viz_type)
        
        # Suggest components based on requirements
        if 'kpi' in analysis['detected_requirements']:
            analysis['suggested_components'].append('KPI Cards Section')
        
        if 'trend' in analysis['detected_requirements']:
            analysis['suggested_components'].append('Time Series Charts')
        
        if 'comparison' in analysis['detected_requirements']:
            analysis['suggested_components'].append('Comparative Bar Charts')
        
        if 'geographic' in analysis['detected_requirements']:
            analysis['suggested_components'].append('Geographic Map Visualization')
        
        # Layout recommendations
        if len(analysis['suggested_components']) > 0:
            analysis['layout_recommendations'] = [
                'Place KPI cards at the top for quick insights',
                'Use main area for primary visualizations',
                'Add filters panel for interactivity',
                'Include detailed tables at the bottom'
            ]
        
        return analysis
