"""
Tiny Recursive Agent Module

Implements a multi-step reasoning agent for processing dashboard design requirements
and generating structured responses for Power BI template creation.
"""

import json
import logging
from typing import Dict, List, Any, Optional
import pandas as pd
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TinyRecursiveAgent:
    """
    A lightweight recursive reasoning agent for dashboard design processing
    """
    
    def __init__(self):
        """Initialize the recursive agent"""
        self.reasoning_steps = []
        self.design_patterns = self._load_design_patterns()
        self.visualization_rules = self._load_visualization_rules()
        
    def _load_design_patterns(self) -> Dict[str, Any]:
        """Load common design patterns for dashboard layouts"""
        return {
            "executive": {
                "layout": "top_kpis_with_main_charts",
                "focus": "high_level_metrics",
                "components": ["kpi_cards", "trend_charts", "comparison_charts"],
                "color_preference": "professional"
            },
            "operational": {
                "layout": "detailed_with_filters",
                "focus": "operational_metrics",
                "components": ["detailed_tables", "real_time_charts", "drill_down"],
                "color_preference": "functional"
            },
            "analytical": {
                "layout": "exploration_focused",
                "focus": "data_analysis",
                "components": ["scatter_plots", "correlation_charts", "distributions"],
                "color_preference": "analytical"
            },
            "sales": {
                "layout": "performance_tracking",
                "focus": "sales_metrics",
                "components": ["revenue_kpis", "trend_analysis", "territory_maps"],
                "color_preference": "energetic"
            },
            "financial": {
                "layout": "financial_reporting",
                "focus": "financial_metrics",
                "components": ["financial_kpis", "variance_analysis", "budget_tracking"],
                "color_preference": "conservative"
            },
            "marketing": {
                "layout": "campaign_performance",
                "focus": "marketing_metrics",
                "components": ["campaign_kpis", "funnel_analysis", "channel_performance"],
                "color_preference": "vibrant"
            }
        }
    
    def _load_visualization_rules(self) -> Dict[str, Any]:
        """Load rules for visualization selection"""
        return {
            "temporal_data": {
                "primary": "line_chart",
                "alternatives": ["area_chart", "column_chart"],
                "best_for": ["trends", "time_series", "forecasting"]
            },
            "categorical_comparison": {
                "primary": "bar_chart",
                "alternatives": ["column_chart", "horizontal_bar"],
                "best_for": ["comparisons", "rankings", "performance"]
            },
            "part_to_whole": {
                "primary": "pie_chart",
                "alternatives": ["donut_chart", "treemap"],
                "best_for": ["proportions", "market_share", "composition"]
            },
            "correlation": {
                "primary": "scatter_plot",
                "alternatives": ["bubble_chart", "correlation_matrix"],
                "best_for": ["relationships", "patterns", "outliers"]
            },
            "distribution": {
                "primary": "histogram",
                "alternatives": ["box_plot", "violin_plot"],
                "best_for": ["data_spread", "normality", "outliers"]
            },
            "geographic": {
                "primary": "map",
                "alternatives": ["choropleth", "bubble_map"],
                "best_for": ["location_data", "regional_analysis", "spatial_patterns"]
            },
            "kpi_metrics": {
                "primary": "card",
                "alternatives": ["gauge", "kpi_visual"],
                "best_for": ["key_metrics", "targets", "performance_indicators"]
            }
        }
    
    def process_design_request(self, 
                             design_prompt: str, 
                             dataset: pd.DataFrame, 
                             data_analysis: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process design request using multi-step reasoning
        
        Args:
            design_prompt: User's design requirements
            dataset: Source dataset
            data_analysis: Previous data analysis results
            
        Returns:
            Dict[str, Any]: Processed design analysis with recommendations
        """
        try:
            logger.info("Starting design request processing with recursive reasoning...")
            
            # Reset reasoning steps
            self.reasoning_steps = []
            
            # Step 1: Parse and understand the design prompt
            prompt_analysis = self._analyze_design_prompt(design_prompt)
            self.reasoning_steps.append("Analyzed design prompt for requirements and intent")
            
            # Step 2: Analyze available data context
            data_context = self._analyze_data_context(dataset, data_analysis)
            self.reasoning_steps.append("Analyzed data context and capabilities")
            
            # Step 3: Match requirements with data capabilities
            feasibility_analysis = self._assess_feasibility(prompt_analysis, data_context)
            self.reasoning_steps.append("Assessed feasibility of requirements against available data")
            
            # Step 4: Generate layout recommendations
            layout_recommendations = self._generate_layout_recommendations(
                prompt_analysis, data_context, feasibility_analysis
            )
            self.reasoning_steps.append("Generated layout and component recommendations")
            
            # Step 5: Create detailed implementation plan
            implementation_plan = self._create_implementation_plan(
                prompt_analysis, layout_recommendations, data_context
            )
            self.reasoning_steps.append("Created detailed implementation plan")
            
            # Step 6: Generate final response
            response = self._compile_response(
                prompt_analysis, data_context, layout_recommendations, 
                implementation_plan, feasibility_analysis
            )
            
            logger.info("Design request processing completed successfully")
            return response
            
        except Exception as e:
            logger.error(f"Error in design request processing: {e}")
            return self._create_fallback_response(design_prompt, dataset)
    
    def _analyze_design_prompt(self, design_prompt: str) -> Dict[str, Any]:
        """Analyze the design prompt to extract requirements"""
        try:
            prompt_lower = design_prompt.lower()
            
            # Extract dashboard type
            dashboard_type = "custom"
            for dtype in self.design_patterns.keys():
                if dtype in prompt_lower:
                    dashboard_type = dtype
                    break
            
            # Extract visualization types mentioned
            mentioned_viz_types = []
            viz_keywords = {
                "chart": ["chart", "graph"],
                "trend": ["trend", "line", "time series", "over time"],
                "comparison": ["compare", "comparison", "vs", "versus"],
                "kpi": ["kpi", "metric", "indicator", "card"],
                "table": ["table", "grid", "list"],
                "map": ["map", "geographic", "location", "regional"],
                "pie": ["pie", "donut", "proportion", "percentage"],
                "bar": ["bar", "column", "ranking"],
                "scatter": ["scatter", "correlation", "relationship"]
            }
            
            for viz_type, keywords in viz_keywords.items():
                if any(keyword in prompt_lower for keyword in keywords):
                    mentioned_viz_types.append(viz_type)
            
            # Extract color preferences
            color_keywords = {
                "blue": ["blue", "navy", "azure"],
                "green": ["green", "emerald", "forest"],
                "red": ["red", "crimson", "ruby"],
                "purple": ["purple", "violet", "lavender"],
                "orange": ["orange", "amber", "gold"],
                "professional": ["professional", "corporate", "business"],
                "vibrant": ["vibrant", "bright", "colorful"],
                "minimal": ["minimal", "clean", "simple"]
            }
            
            color_preferences = []
            for color, keywords in color_keywords.items():
                if any(keyword in prompt_lower for keyword in keywords):
                    color_preferences.append(color)
            
            # Extract specific requirements
            requirements = []
            requirement_patterns = [
                (r"include.*filter", "interactive_filters"),
                (r"drill.?down", "drill_down_capability"),
                (r"real.?time", "real_time_updates"),
                (r"mobile", "mobile_responsive"),
                (r"export", "export_capability"),
                (r"share", "sharing_features")
            ]
            
            for pattern, requirement in requirement_patterns:
                if re.search(pattern, prompt_lower):
                    requirements.append(requirement)
            
            return {
                "original_prompt": design_prompt,
                "dashboard_type": dashboard_type,
                "mentioned_visualizations": mentioned_viz_types,
                "color_preferences": color_preferences,
                "specific_requirements": requirements,
                "complexity_score": self._calculate_complexity_score(design_prompt),
                "intent_analysis": self._analyze_intent(design_prompt)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing design prompt: {e}")
            return {"original_prompt": design_prompt, "error": str(e)}
    
    def _analyze_data_context(self, dataset: pd.DataFrame, 
                             data_analysis: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze the data context to understand capabilities"""
        try:
            # Basic data characteristics
            numeric_cols = list(dataset.select_dtypes(include=['number']).columns)
            categorical_cols = list(dataset.select_dtypes(include=['object', 'category']).columns)
            datetime_cols = list(dataset.select_dtypes(include=['datetime64']).columns)
            
            # Determine data capabilities
            capabilities = []
            if datetime_cols:
                capabilities.extend(["time_series_analysis", "trend_visualization", "temporal_filtering"])
            if len(numeric_cols) >= 2:
                capabilities.extend(["correlation_analysis", "comparative_analysis"])
            if categorical_cols:
                capabilities.extend(["categorical_analysis", "segmentation", "filtering"])
            if any("location" in col.lower() or "country" in col.lower() or "region" in col.lower() 
                   for col in categorical_cols):
                capabilities.append("geographic_visualization")
            
            # Assess data quality for visualization
            data_quality_score = 100
            missing_ratio = dataset.isnull().sum().sum() / dataset.size
            if missing_ratio > 0.1:
                data_quality_score -= 20
            if dataset.duplicated().sum() > 0:
                data_quality_score -= 10
            
            # Suggest primary metrics
            primary_metrics = []
            for col in numeric_cols[:5]:  # Top 5 numeric columns
                col_lower = col.lower()
                if any(keyword in col_lower for keyword in ['revenue', 'sales', 'profit', 'amount', 'value', 'total']):
                    primary_metrics.append(col)
            
            if not primary_metrics:
                primary_metrics = numeric_cols[:3]  # Default to first 3 numeric columns
            
            return {
                "data_shape": {"rows": len(dataset), "columns": len(dataset.columns)},
                "column_types": {
                    "numeric": numeric_cols,
                    "categorical": categorical_cols,
                    "datetime": datetime_cols
                },
                "capabilities": capabilities,
                "data_quality_score": data_quality_score,
                "primary_metrics": primary_metrics,
                "recommended_dimensions": categorical_cols[:3] + datetime_cols[:1],
                "complexity_level": self._assess_data_complexity(dataset),
                "analysis_results": data_analysis or {}
            }
            
        except Exception as e:
            logger.error(f"Error analyzing data context: {e}")
            return {"error": str(e)}
    
    def _assess_feasibility(self, prompt_analysis: Dict[str, Any], 
                           data_context: Dict[str, Any]) -> Dict[str, Any]:
        """Assess feasibility of prompt requirements against available data"""
        try:
            feasible_requirements = []
            challenging_requirements = []
            impossible_requirements = []
            
            mentioned_viz = prompt_analysis.get("mentioned_visualizations", [])
            data_capabilities = data_context.get("capabilities", [])
            
            # Check each mentioned visualization type
            for viz_type in mentioned_viz:
                if viz_type == "trend" and "time_series_analysis" in data_capabilities:
                    feasible_requirements.append(f"{viz_type} visualization (time data available)")
                elif viz_type == "comparison" and data_context["column_types"]["categorical"]:
                    feasible_requirements.append(f"{viz_type} visualization (categorical data available)")
                elif viz_type == "map" and "geographic_visualization" in data_capabilities:
                    feasible_requirements.append(f"{viz_type} visualization (geographic data detected)")
                elif viz_type in ["chart", "kpi", "table", "bar", "scatter"]:
                    feasible_requirements.append(f"{viz_type} visualization (supported with available data)")
                else:
                    challenging_requirements.append(f"{viz_type} visualization (limited data support)")
            
            # Assess specific requirements
            specific_reqs = prompt_analysis.get("specific_requirements", [])
            for req in specific_reqs:
                if req in ["interactive_filters", "drill_down_capability"]:
                    if data_context["column_types"]["categorical"]:
                        feasible_requirements.append(f"{req} (categorical data available for filtering)")
                    else:
                        challenging_requirements.append(f"{req} (limited categorical data)")
                else:
                    feasible_requirements.append(f"{req} (can be implemented)")
            
            # Calculate overall feasibility score
            total_requirements = len(mentioned_viz) + len(specific_reqs)
            feasible_count = len(feasible_requirements)
            feasibility_score = (feasible_count / max(total_requirements, 1)) * 100
            
            return {
                "feasibility_score": feasibility_score,
                "feasible_requirements": feasible_requirements,
                "challenging_requirements": challenging_requirements,
                "impossible_requirements": impossible_requirements,
                "overall_assessment": self._get_feasibility_assessment(feasibility_score),
                "recommendations": self._get_feasibility_recommendations(
                    feasibility_score, challenging_requirements
                )
            }
            
        except Exception as e:
            logger.error(f"Error assessing feasibility: {e}")
            return {"feasibility_score": 50, "error": str(e)}
    
    def _generate_layout_recommendations(self, prompt_analysis: Dict[str, Any], 
                                       data_context: Dict[str, Any], 
                                       feasibility: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed layout recommendations"""
        try:
            dashboard_type = prompt_analysis.get("dashboard_type", "custom")
            pattern = self.design_patterns.get(dashboard_type, self.design_patterns["executive"])
            
            # Create layout structure
            layout = {
                "type": dashboard_type,
                "structure": pattern["layout"],
                "sections": {}
            }
            
            # Top section - KPIs
            primary_metrics = data_context.get("primary_metrics", [])
            if primary_metrics and ("kpi" in prompt_analysis.get("mentioned_visualizations", []) or 
                                   dashboard_type in ["executive", "sales", "financial"]):
                layout["sections"]["top"] = {
                    "type": "kpi_section",
                    "components": [
                        {"type": "kpi_card", "metric": metric, "position": i} 
                        for i, metric in enumerate(primary_metrics[:4])
                    ],
                    "height": "120px"
                }
            
            # Main section - Primary visualizations
            main_components = []
            datetime_cols = data_context["column_types"]["datetime"]
            categorical_cols = data_context["column_types"]["categorical"]
            numeric_cols = data_context["column_types"]["numeric"]
            
            if datetime_cols and numeric_cols:
                main_components.append({
                    "type": "line_chart",
                    "title": "Trend Analysis",
                    "x_axis": datetime_cols[0],
                    "y_axis": numeric_cols[0],
                    "position": {"x": 0, "y": 0, "width": "60%", "height": "300px"}
                })
            
            if categorical_cols and numeric_cols:
                main_components.append({
                    "type": "bar_chart",
                    "title": "Category Comparison",
                    "x_axis": categorical_cols[0],
                    "y_axis": numeric_cols[0],
                    "position": {"x": "60%", "y": 0, "width": "40%", "height": "300px"}
                })
            
            layout["sections"]["main"] = {
                "type": "visualization_section",
                "components": main_components,
                "height": "400px"
            }
            
            # Secondary section - Additional visualizations
            secondary_components = []
            if len(numeric_cols) >= 2:
                secondary_components.append({
                    "type": "scatter_plot",
                    "title": "Relationship Analysis",
                    "x_axis": numeric_cols[0],
                    "y_axis": numeric_cols[1],
                    "position": {"x": 0, "y": 0, "width": "50%", "height": "250px"}
                })
            
            if categorical_cols and numeric_cols and len(set(data_context["column_types"]["categorical"][0] 
                                                           if categorical_cols else [])) <= 8:
                secondary_components.append({
                    "type": "pie_chart",
                    "title": "Distribution Analysis",
                    "category": categorical_cols[0] if categorical_cols else None,
                    "value": numeric_cols[0] if numeric_cols else None,
                    "position": {"x": "50%", "y": 0, "width": "50%", "height": "250px"}
                })
            
            if secondary_components:
                layout["sections"]["secondary"] = {
                    "type": "secondary_visualizations",
                    "components": secondary_components,
                    "height": "300px"
                }
            
            # Bottom section - Detailed data
            if "table" in prompt_analysis.get("mentioned_visualizations", []) or dashboard_type == "operational":
                important_cols = (numeric_cols[:3] + categorical_cols[:3] + datetime_cols[:1])[:6]
                layout["sections"]["bottom"] = {
                    "type": "data_section",
                    "components": [{
                        "type": "table",
                        "title": "Detailed Data",
                        "columns": important_cols,
                        "position": {"x": 0, "y": 0, "width": "100%", "height": "200px"}
                    }],
                    "height": "250px"
                }
            
            # Sidebar - Filters
            if prompt_analysis.get("specific_requirements") and "interactive_filters" in prompt_analysis["specific_requirements"]:
                filter_components = []
                for col in categorical_cols[:3]:
                    filter_components.append({
                        "type": "slicer",
                        "column": col,
                        "title": f"{col.replace('_', ' ').title()} Filter"
                    })
                
                if datetime_cols:
                    filter_components.append({
                        "type": "date_slicer",
                        "column": datetime_cols[0],
                        "title": "Date Range"
                    })
                
                layout["sidebar"] = {
                    "type": "filter_section",
                    "components": filter_components,
                    "width": "200px"
                }
            
            return {
                "layout": layout,
                "total_components": sum(len(section.get("components", [])) for section in layout["sections"].values()),
                "estimated_complexity": self._estimate_layout_complexity(layout),
                "implementation_notes": self._generate_implementation_notes(layout, data_context)
            }
            
        except Exception as e:
            logger.error(f"Error generating layout recommendations: {e}")
            return {"layout": {}, "error": str(e)}
    
    def _create_implementation_plan(self, prompt_analysis: Dict[str, Any], 
                                  layout_recommendations: Dict[str, Any], 
                                  data_context: Dict[str, Any]) -> Dict[str, Any]:
        """Create detailed implementation plan"""
        try:
            layout = layout_recommendations.get("layout", {})
            
            implementation_steps = []
            component_specifications = {}
            
            # Step 1: Data preparation
            implementation_steps.append({
                "step": 1,
                "title": "Data Model Creation",
                "actions": [
                    "Create main data table with proper column types",
                    "Define relationships if multiple tables needed",
                    "Create calculated measures for key metrics"
                ],
                "estimated_time": "Low"
            })
            
            # Step 2: KPI implementation
            if "top" in layout.get("sections", {}):
                kpi_components = layout["sections"]["top"]["components"]
                implementation_steps.append({
                    "step": 2,
                    "title": "KPI Cards Implementation",
                    "actions": [
                        f"Create KPI card for {comp['metric']}" for comp in kpi_components
                    ],
                    "estimated_time": "Low"
                })
                
                for comp in kpi_components:
                    component_specifications[f"kpi_{comp['metric']}"] = {
                        "type": "card",
                        "measure": f"Total {comp['metric']}",
                        "formatting": "auto",
                        "conditional_formatting": True
                    }
            
            # Step 3: Main visualizations
            if "main" in layout.get("sections", {}):
                main_components = layout["sections"]["main"]["components"]
                implementation_steps.append({
                    "step": 3,
                    "title": "Primary Visualizations",
                    "actions": [
                        f"Create {comp['type']} for {comp.get('title', 'analysis')}" 
                        for comp in main_components
                    ],
                    "estimated_time": "Medium"
                })
                
                for comp in main_components:
                    component_specifications[f"main_{comp['type']}"] = {
                        "type": comp["type"],
                        "x_axis": comp.get("x_axis"),
                        "y_axis": comp.get("y_axis"),
                        "title": comp.get("title"),
                        "interactions": "enabled"
                    }
            
            # Step 4: Secondary visualizations
            if "secondary" in layout.get("sections", {}):
                secondary_components = layout["sections"]["secondary"]["components"]
                implementation_steps.append({
                    "step": 4,
                    "title": "Secondary Visualizations",
                    "actions": [
                        f"Create {comp['type']} for {comp.get('title', 'analysis')}" 
                        for comp in secondary_components
                    ],
                    "estimated_time": "Medium"
                })
            
            # Step 5: Filters and interactivity
            if "sidebar" in layout:
                filter_components = layout["sidebar"]["components"]
                implementation_steps.append({
                    "step": 5,
                    "title": "Interactive Filters",
                    "actions": [
                        f"Create {comp['type']} for {comp['column']}" 
                        for comp in filter_components
                    ],
                    "estimated_time": "Low"
                })
            
            # Step 6: Styling and themes
            color_prefs = prompt_analysis.get("color_preferences", ["professional"])
            implementation_steps.append({
                "step": 6,
                "title": "Styling and Themes",
                "actions": [
                    f"Apply {color_prefs[0]} color scheme",
                    "Configure consistent formatting",
                    "Set up responsive layout"
                ],
                "estimated_time": "Low"
            })
            
            return {
                "implementation_steps": implementation_steps,
                "component_specifications": component_specifications,
                "total_estimated_time": self._calculate_total_time(implementation_steps),
                "complexity_assessment": layout_recommendations.get("estimated_complexity", "Medium"),
                "success_criteria": self._define_success_criteria(prompt_analysis, layout)
            }
            
        except Exception as e:
            logger.error(f"Error creating implementation plan: {e}")
            return {"implementation_steps": [], "error": str(e)}
    
    def _compile_response(self, prompt_analysis: Dict[str, Any], 
                         data_context: Dict[str, Any], 
                         layout_recommendations: Dict[str, Any], 
                         implementation_plan: Dict[str, Any], 
                         feasibility: Dict[str, Any]) -> Dict[str, Any]:
        """Compile the final response"""
        try:
            # Create interpretation summary
            interpretation = self._create_interpretation_summary(
                prompt_analysis, feasibility, data_context
            )
            
            # Extract key layout elements
            layout = layout_recommendations.get("layout", {})
            layout_summary = {}
            
            for section_name, section_data in layout.get("sections", {}).items():
                components = section_data.get("components", [])
                layout_summary[section_name.title()] = [
                    f"{comp.get('type', 'component').replace('_', ' ').title()}: {comp.get('title', comp.get('metric', 'Analysis'))}"
                    for comp in components
                ]
            
            # Create suggested visuals list
            suggested_visuals = []
            for section_data in layout.get("sections", {}).values():
                for comp in section_data.get("components", []):
                    viz_title = f"{comp.get('type', 'visual').replace('_', ' ').title()}"
                    if comp.get("title"):
                        viz_title += f" - {comp['title']}"
                    suggested_visuals.append(viz_title)
            
            # Add filter components
            if "sidebar" in layout:
                for comp in layout["sidebar"].get("components", []):
                    suggested_visuals.append(f"Filter - {comp.get('title', comp.get('column', 'Filter'))}")
            
            return {
                "interpretation": interpretation,
                "layout": layout_summary,
                "suggested_visuals": suggested_visuals,
                "feasibility_score": feasibility.get("feasibility_score", 75),
                "implementation_complexity": implementation_plan.get("complexity_assessment", "Medium"),
                "reasoning_steps": self.reasoning_steps,
                "data_compatibility": {
                    "score": data_context.get("data_quality_score", 80),
                    "primary_metrics": data_context.get("primary_metrics", []),
                    "available_dimensions": data_context.get("recommended_dimensions", [])
                },
                "recommendations": feasibility.get("recommendations", []),
                "implementation_plan": implementation_plan.get("implementation_steps", []),
                "success_criteria": implementation_plan.get("success_criteria", [])
            }
            
        except Exception as e:
            logger.error(f"Error compiling response: {e}")
            return {"error": f"Failed to compile response: {str(e)}"}
    
    def _create_fallback_response(self, design_prompt: str, dataset: pd.DataFrame) -> Dict[str, Any]:
        """Create a fallback response when processing fails"""
        try:
            numeric_cols = list(dataset.select_dtypes(include=['number']).columns)
            categorical_cols = list(dataset.select_dtypes(include=['object', 'category']).columns)
            
            return {
                "interpretation": f"Basic analysis of design request: '{design_prompt[:100]}...' with dataset containing {len(dataset)} rows and {len(dataset.columns)} columns.",
                "layout": {
                    "Top Section": ["KPI Cards for key metrics"] if numeric_cols else [],
                    "Main Section": ["Basic charts for data visualization"],
                    "Bottom Section": ["Data table for detailed view"]
                },
                "suggested_visuals": [
                    "KPI Cards for key metrics",
                    "Bar chart for categorical data",
                    "Line chart for trends",
                    "Data table"
                ],
                "feasibility_score": 70,
                "implementation_complexity": "Medium",
                "reasoning_steps": ["Fallback processing applied due to error in main analysis"],
                "data_compatibility": {
                    "score": 75,
                    "primary_metrics": numeric_cols[:3],
                    "available_dimensions": categorical_cols[:3]
                },
                "recommendations": ["Use available data for basic visualizations"],
                "fallback_mode": True
            }
            
        except Exception as e:
            logger.error(f"Error in fallback response: {e}")
            return {"error": "Complete processing failure", "interpretation": "Unable to process request"}
    
    def _calculate_complexity_score(self, design_prompt: str) -> int:
        """Calculate complexity score based on prompt content"""
        complexity_keywords = {
            "high": ["interactive", "real-time", "advanced", "complex", "drill-down", "multi-level"],
            "medium": ["filter", "comparison", "trend", "analysis", "dashboard"],
            "low": ["simple", "basic", "chart", "table", "display"]
        }
        
        score = 0
        prompt_lower = design_prompt.lower()
        
        for level, keywords in complexity_keywords.items():
            for keyword in keywords:
                if keyword in prompt_lower:
                    if level == "high":
                        score += 3
                    elif level == "medium":
                        score += 2
                    else:
                        score += 1
        
        return min(score, 10)  # Cap at 10
    
    def _analyze_intent(self, design_prompt: str) -> str:
        """Analyze the intent behind the design prompt"""
        prompt_lower = design_prompt.lower()
        
        intent_patterns = {
            "monitoring": ["monitor", "track", "watch", "observe", "status"],
            "analysis": ["analyze", "understand", "explore", "investigate", "examine"],
            "reporting": ["report", "summary", "overview", "show", "display"],
            "comparison": ["compare", "versus", "vs", "against", "difference"],
            "performance": ["performance", "efficiency", "productivity", "success"]
        }
        
        detected_intents = []
        for intent, keywords in intent_patterns.items():
            if any(keyword in prompt_lower for keyword in keywords):
                detected_intents.append(intent)
        
        if not detected_intents:
            return "general_visualization"
        
        return detected_intents[0]  # Return primary intent
    
    def _assess_data_complexity(self, dataset: pd.DataFrame) -> str:
        """Assess the complexity level of the dataset"""
        rows, cols = dataset.shape
        
        if rows > 100000 or cols > 50:
            return "high"
        elif rows > 10000 or cols > 20:
            return "medium"
        else:
            return "low"
    
    def _get_feasibility_assessment(self, score: float) -> str:
        """Get feasibility assessment based on score"""
        if score >= 80:
            return "Highly Feasible - All requirements can be implemented effectively"
        elif score >= 60:
            return "Mostly Feasible - Most requirements can be implemented with minor adjustments"
        elif score >= 40:
            return "Partially Feasible - Some requirements may need modification"
        else:
            return "Challenging - Significant adjustments needed for implementation"
    
    def _get_feasibility_recommendations(self, score: float, challenging_reqs: List[str]) -> List[str]:
        """Get recommendations based on feasibility analysis"""
        recommendations = []
        
        if score < 60:
            recommendations.append("Consider simplifying visualization requirements")
        
        if challenging_reqs:
            recommendations.append(f"Review challenging requirements: {', '.join(challenging_reqs)}")
        
        if score >= 80:
            recommendations.append("Proceed with implementation as planned")
        
        recommendations.append("Ensure data quality before dashboard creation")
        recommendations.append("Plan for iterative development and testing")
        
        return recommendations
    
    def _estimate_layout_complexity(self, layout: Dict[str, Any]) -> str:
        """Estimate implementation complexity of layout"""
        total_components = 0
        
        for section in layout.get("sections", {}).values():
            total_components += len(section.get("components", []))
        
        if "sidebar" in layout:
            total_components += len(layout["sidebar"].get("components", []))
        
        if total_components > 10:
            return "High"
        elif total_components > 5:
            return "Medium"
        else:
            return "Low"
    
    def _generate_implementation_notes(self, layout: Dict[str, Any], 
                                     data_context: Dict[str, Any]) -> List[str]:
        """Generate implementation notes for the layout"""
        notes = []
        
        if data_context.get("data_quality_score", 100) < 80:
            notes.append("Address data quality issues before implementing visualizations")
        
        if len(data_context.get("column_types", {}).get("categorical", [])) > 10:
            notes.append("Consider grouping high-cardinality categorical data")
        
        if layout.get("sections", {}).get("top"):
            notes.append("Implement KPI cards first for immediate value")
        
        notes.append("Test dashboard performance with full dataset")
        notes.append("Plan for mobile responsiveness")
        
        return notes
    
    def _calculate_total_time(self, implementation_steps: List[Dict[str, Any]]) -> str:
        """Calculate total estimated implementation time"""
        time_mapping = {"Low": 1, "Medium": 2, "High": 3}
        total_time = sum(time_mapping.get(step.get("estimated_time", "Medium"), 2) 
                        for step in implementation_steps)
        
        if total_time <= 3:
            return "Low"
        elif total_time <= 6:
            return "Medium"
        else:
            return "High"
    
    def _define_success_criteria(self, prompt_analysis: Dict[str, Any], 
                               layout: Dict[str, Any]) -> List[str]:
        """Define success criteria for the implementation"""
        criteria = [
            "Dashboard loads within acceptable time frame",
            "All visualizations display data correctly",
            "Interactive elements function as expected"
        ]
        
        if "interactive_filters" in prompt_analysis.get("specific_requirements", []):
            criteria.append("Filters update visualizations dynamically")
        
        if layout.get("sections", {}).get("top"):
            criteria.append("KPI cards show accurate metric values")
        
        criteria.extend([
            "Dashboard maintains consistent styling",
            "Data refreshes successfully",
            "Export functionality works correctly"
        ])
        
        return criteria
    
    def _create_interpretation_summary(self, prompt_analysis: Dict[str, Any], 
                                     feasibility: Dict[str, Any], 
                                     data_context: Dict[str, Any]) -> str:
        """Create a comprehensive interpretation summary"""
        try:
            dashboard_type = prompt_analysis.get("dashboard_type", "custom").title()
            feasibility_score = feasibility.get("feasibility_score", 75)
            data_quality = data_context.get("data_quality_score", 80)
            
            interpretation_parts = [
                f"Design request interpreted as {dashboard_type} dashboard type.",
                f"Requirements feasibility assessed at {feasibility_score:.0f}%.",
                f"Data quality score: {data_quality:.0f}%."
            ]
            
            mentioned_viz = prompt_analysis.get("mentioned_visualizations", [])
            if mentioned_viz:
                interpretation_parts.append(f"Requested visualization types: {', '.join(mentioned_viz)}.")
            
            capabilities = data_context.get("capabilities", [])
            if capabilities:
                interpretation_parts.append(f"Data supports: {', '.join(capabilities[:3])}.")
            
            if feasibility_score >= 80:
                interpretation_parts.append("Implementation is highly feasible with available data.")
            elif feasibility_score >= 60:
                interpretation_parts.append("Implementation is feasible with minor adjustments.")
            else:
                interpretation_parts.append("Implementation requires significant data or requirement adjustments.")
            
            return " ".join(interpretation_parts)
            
        except Exception as e:
            logger.error(f"Error creating interpretation summary: {e}")
            return f"Basic analysis completed for dashboard design request with {len(data_context.get('column_types', {}).get('numeric', []))} metrics available."
