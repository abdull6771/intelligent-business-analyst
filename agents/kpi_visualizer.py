"""
Agent C: KPI Visualizer
Creates charts, dashboards, and visual summaries from financial data
"""
import os
from typing import Dict, List, Optional, Tuple
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import config

class KPIVisualizer:
    """
    Creates visualizations and dashboards from financial KPIs
    Supports both static (matplotlib) and interactive (plotly) visualizations
    """
    
    def __init__(self):
        self.kpi_data = {}
        self.charts = []
        
    def create_dashboard(self, data: Dict[str, any], output_dir: str = None) -> Dict[str, str]:
        """
        Create a comprehensive dashboard with multiple visualizations
        
        Args:
            data: Dictionary containing financial data and metrics
            output_dir: Directory to save charts (default: config.CHARTS_DIR)
            
        Returns:
            Dictionary mapping chart types to file paths
        """
        if output_dir is None:
            output_dir = config.CHARTS_DIR
        
        os.makedirs(output_dir, exist_ok=True)
        
        chart_paths = {}
        
        # Extract different types of data
        metrics = data.get("metrics", {})
        tables = data.get("tables", [])
        
        # Create revenue chart if revenue data exists
        if metrics.get("revenue"):
            revenue_path = self.create_revenue_chart(metrics["revenue"], output_dir)
            if revenue_path:
                chart_paths["revenue"] = revenue_path
        
        # Create profit chart
        if metrics.get("profit"):
            profit_path = self.create_profit_chart(metrics["profit"], output_dir)
            if profit_path:
                chart_paths["profit"] = profit_path
        
        # Create margins chart
        if metrics.get("margins"):
            margins_path = self.create_margins_chart(metrics["margins"], output_dir)
            if margins_path:
                chart_paths["margins"] = margins_path
        
        # Create KPI summary dashboard
        summary_path = self.create_kpi_summary(metrics, output_dir)
        if summary_path:
            chart_paths["kpi_summary"] = summary_path
        
        # Create interactive dashboard
        interactive_path = self.create_interactive_dashboard(data, output_dir)
        if interactive_path:
            chart_paths["interactive"] = interactive_path
        
        self.charts = list(chart_paths.values())
        return chart_paths
    
    def create_revenue_chart(self, revenue_data: List[Dict], output_dir: str) -> Optional[str]:
        """Create a revenue visualization"""
        if not revenue_data:
            return None
        
        try:
            # Extract values and prepare data
            values = []
            labels = []
            
            for item in revenue_data:
                value = item.get("value", 0)
                unit = item.get("unit", "")
                
                # Convert to consistent units (millions)
                if unit.lower() in ['billion', 'b']:
                    value *= 1000
                elif unit.lower() in ['thousand', 'k']:
                    value /= 1000
                
                values.append(value)
                labels.append(f"${value:.1f}M")
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(range(len(values)), values, color='#2E86AB', alpha=0.8)
            
            ax.set_xlabel('Revenue Entries', fontsize=12, fontweight='bold')
            ax.set_ylabel('Revenue (Millions $)', fontsize=12, fontweight='bold')
            ax.set_title('Revenue Analysis', fontsize=14, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3, linestyle='--')
            
            # Add value labels on bars
            for i, (bar, label) in enumerate(zip(bars, labels)):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       label, ha='center', va='bottom', fontsize=10)
            
            plt.tight_layout()
            
            output_path = os.path.join(output_dir, "revenue_chart.png")
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating revenue chart: {e}")
            return None
    
    def create_profit_chart(self, profit_data: List[Dict], output_dir: str) -> Optional[str]:
        """Create a profit/earnings visualization"""
        if not profit_data:
            return None
        
        try:
            values = []
            for item in profit_data:
                value = item.get("value", 0)
                unit = item.get("unit", "")
                
                if unit.lower() in ['billion', 'b']:
                    value *= 1000
                elif unit.lower() in ['thousand', 'k']:
                    value /= 1000
                
                values.append(value)
            
            fig, ax = plt.subplots(figsize=(10, 6))
            colors = ['#06A77D' if v >= 0 else '#D62828' for v in values]
            bars = ax.bar(range(len(values)), values, color=colors, alpha=0.8)
            
            ax.set_xlabel('Profit Entries', fontsize=12, fontweight='bold')
            ax.set_ylabel('Profit (Millions $)', fontsize=12, fontweight='bold')
            ax.set_title('Profit/Earnings Analysis', fontsize=14, fontweight='bold', pad=20)
            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
            ax.grid(True, alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            
            output_path = os.path.join(output_dir, "profit_chart.png")
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating profit chart: {e}")
            return None
    
    def create_margins_chart(self, margins_data: List[Dict], output_dir: str) -> Optional[str]:
        """Create a margins visualization"""
        if not margins_data:
            return None
        
        try:
            margin_types = {}
            for item in margins_data:
                margin_type = item.get("type", "margin")
                value = item.get("value", 0)
                
                if margin_type not in margin_types:
                    margin_types[margin_type] = []
                margin_types[margin_type].append(value)
            
            # Calculate average for each type
            avg_margins = {k: sum(v)/len(v) for k, v in margin_types.items()}
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            types = list(avg_margins.keys())
            values = list(avg_margins.values())
            
            bars = ax.barh(types, values, color='#F77F00', alpha=0.8)
            
            ax.set_xlabel('Margin (%)', fontsize=12, fontweight='bold')
            ax.set_title('Profit Margins Analysis', fontsize=14, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3, linestyle='--', axis='x')
            
            # Add value labels
            for i, (bar, value) in enumerate(zip(bars, values)):
                width = bar.get_width()
                ax.text(width, bar.get_y() + bar.get_height()/2.,
                       f'{value:.1f}%', ha='left', va='center', fontsize=10, 
                       fontweight='bold')
            
            plt.tight_layout()
            
            output_path = os.path.join(output_dir, "margins_chart.png")
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating margins chart: {e}")
            return None
    
    def create_kpi_summary(self, metrics: Dict[str, any], output_dir: str) -> Optional[str]:
        """Create a KPI summary dashboard"""
        try:
            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            fig.suptitle('Financial KPI Summary Dashboard', fontsize=16, fontweight='bold')
            
            # KPI 1: Revenue Summary
            ax1 = axes[0, 0]
            if metrics.get("revenue"):
                revenue_values = [item.get("value", 0) for item in metrics["revenue"]]
                ax1.plot(revenue_values, marker='o', linewidth=2, markersize=8, color='#2E86AB')
                ax1.fill_between(range(len(revenue_values)), revenue_values, alpha=0.3, color='#2E86AB')
                ax1.set_title('Revenue Trend', fontweight='bold')
                ax1.set_ylabel('Value', fontweight='bold')
                ax1.grid(True, alpha=0.3)
            else:
                ax1.text(0.5, 0.5, 'No Revenue Data', ha='center', va='center', fontsize=12)
                ax1.set_title('Revenue Trend', fontweight='bold')
            
            # KPI 2: Profit Summary
            ax2 = axes[0, 1]
            if metrics.get("profit"):
                profit_values = [item.get("value", 0) for item in metrics["profit"]]
                colors = ['#06A77D' if v >= 0 else '#D62828' for v in profit_values]
                ax2.bar(range(len(profit_values)), profit_values, color=colors, alpha=0.8)
                ax2.set_title('Profit Analysis', fontweight='bold')
                ax2.set_ylabel('Value', fontweight='bold')
                ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
                ax2.grid(True, alpha=0.3)
            else:
                ax2.text(0.5, 0.5, 'No Profit Data', ha='center', va='center', fontsize=12)
                ax2.set_title('Profit Analysis', fontweight='bold')
            
            # KPI 3: Metrics Count
            ax3 = axes[1, 0]
            metric_counts = {
                'Revenue': len(metrics.get("revenue", [])),
                'Profit': len(metrics.get("profit", [])),
                'EPS': len(metrics.get("eps", [])),
                'Margins': len(metrics.get("margins", [])),
                'Growth': len(metrics.get("growth_rates", []))
            }
            
            # Filter out zero values
            metric_counts = {k: v for k, v in metric_counts.items() if v > 0}
            
            if metric_counts:
                colors_pie = ['#2E86AB', '#06A77D', '#F77F00', '#D62828', '#9B59B6']
                ax3.pie(metric_counts.values(), labels=metric_counts.keys(), autopct='%1.1f%%',
                       colors=colors_pie[:len(metric_counts)], startangle=90)
                ax3.set_title('Metrics Distribution', fontweight='bold')
            else:
                ax3.text(0.5, 0.5, 'No Metrics Data', ha='center', va='center', fontsize=12)
                ax3.set_title('Metrics Distribution', fontweight='bold')
            
            # KPI 4: Growth Rates
            ax4 = axes[1, 1]
            if metrics.get("growth_rates"):
                growth_values = [item.get("value", 0) for item in metrics["growth_rates"]]
                colors = ['#06A77D' if v >= 0 else '#D62828' for v in growth_values]
                ax4.bar(range(len(growth_values)), growth_values, color=colors, alpha=0.8)
                ax4.set_title('Growth Rates (%)', fontweight='bold')
                ax4.set_ylabel('Percentage', fontweight='bold')
                ax4.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
                ax4.grid(True, alpha=0.3)
            else:
                ax4.text(0.5, 0.5, 'No Growth Data', ha='center', va='center', fontsize=12)
                ax4.set_title('Growth Rates (%)', fontweight='bold')
            
            plt.tight_layout()
            
            output_path = os.path.join(output_dir, "kpi_summary_dashboard.png")
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating KPI summary: {e}")
            return None
    
    def create_interactive_dashboard(self, data: Dict[str, any], output_dir: str) -> Optional[str]:
        """Create an interactive HTML dashboard using Plotly"""
        try:
            metrics = data.get("metrics", {})
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Revenue Overview', 'Profit Analysis', 
                              'Margins Comparison', 'Growth Metrics'),
                specs=[[{'type': 'bar'}, {'type': 'bar'}],
                      [{'type': 'bar'}, {'type': 'scatter'}]]
            )
            
            # Revenue chart
            if metrics.get("revenue"):
                revenue_values = [item.get("value", 0) for item in metrics["revenue"]]
                fig.add_trace(
                    go.Bar(y=revenue_values, name='Revenue', 
                          marker_color='#2E86AB', showlegend=False),
                    row=1, col=1
                )
            
            # Profit chart
            if metrics.get("profit"):
                profit_values = [item.get("value", 0) for item in metrics["profit"]]
                colors = ['#06A77D' if v >= 0 else '#D62828' for v in profit_values]
                fig.add_trace(
                    go.Bar(y=profit_values, name='Profit',
                          marker_color=colors, showlegend=False),
                    row=1, col=2
                )
            
            # Margins chart
            if metrics.get("margins"):
                margin_types = {}
                for item in metrics["margins"]:
                    margin_type = item.get("type", "margin")
                    value = item.get("value", 0)
                    if margin_type not in margin_types:
                        margin_types[margin_type] = []
                    margin_types[margin_type].append(value)
                
                avg_margins = {k: sum(v)/len(v) for k, v in margin_types.items()}
                
                fig.add_trace(
                    go.Bar(x=list(avg_margins.keys()), y=list(avg_margins.values()),
                          name='Margins', marker_color='#F77F00', showlegend=False),
                    row=2, col=1
                )
            
            # Growth rates
            if metrics.get("growth_rates"):
                growth_values = [item.get("value", 0) for item in metrics["growth_rates"]]
                fig.add_trace(
                    go.Scatter(y=growth_values, mode='lines+markers',
                             name='Growth Rate', line=dict(color='#9B59B6', width=3),
                             marker=dict(size=10), showlegend=False),
                    row=2, col=2
                )
            
            # Update layout
            fig.update_layout(
                title_text="Interactive Financial Dashboard",
                title_font_size=20,
                height=800,
                showlegend=False,
                template='plotly_white'
            )
            
            output_path = os.path.join(output_dir, "interactive_dashboard.html")
            fig.write_html(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"Error creating interactive dashboard: {e}")
            return None
    
    def create_custom_chart(self, data: pd.DataFrame, chart_type: str, 
                          title: str, output_dir: str, filename: str) -> Optional[str]:
        """
        Create a custom chart from DataFrame
        
        Args:
            data: DataFrame containing the data
            chart_type: Type of chart ('line', 'bar', 'pie', 'scatter')
            title: Chart title
            output_dir: Output directory
            filename: Output filename
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            if chart_type == 'line':
                data.plot(kind='line', ax=ax, marker='o', linewidth=2)
            elif chart_type == 'bar':
                data.plot(kind='bar', ax=ax, alpha=0.8)
            elif chart_type == 'pie':
                data.plot(kind='pie', ax=ax, autopct='%1.1f%%')
            elif chart_type == 'scatter':
                if len(data.columns) >= 2:
                    ax.scatter(data.iloc[:, 0], data.iloc[:, 1], alpha=0.6, s=100)
            
            ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            output_path = os.path.join(output_dir, filename)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating custom chart: {e}")
            return None
    
    def generate_visualization_summary(self) -> str:
        """Generate a summary of created visualizations"""
        if not self.charts:
            return "No visualizations created yet."
        
        summary = []
        summary.append("=" * 60)
        summary.append("VISUALIZATION SUMMARY")
        summary.append("=" * 60)
        summary.append(f"\nTotal Charts Created: {len(self.charts)}")
        summary.append("\nChart Files:")
        
        for i, chart_path in enumerate(self.charts, 1):
            summary.append(f"  {i}. {os.path.basename(chart_path)}")
        
        summary.append("\n" + "=" * 60)
        
        return "\n".join(summary)


if __name__ == "__main__":
    # Test the visualizer
    visualizer = KPIVisualizer()
    print("KPI Visualizer initialized successfully")
