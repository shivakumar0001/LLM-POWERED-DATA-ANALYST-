import plotly.express as px
import pandas as pd

def create_visualization(df, chart_type=None):
    """Visualization agent - creates charts automatically"""
    if df is None or len(df) == 0:
        return None
    
    # Convert to DataFrame if Series
    if isinstance(df, pd.Series):
        df = df.to_frame()
    
    # Auto-detect chart type if not specified
    if chart_type is None:
        chart_type = detect_chart_type(df)
    
    try:
        if chart_type == "bar":
            fig = px.bar(df, x=df.columns[0], y=df.columns[1] if len(df.columns) > 1 else None)
        elif chart_type == "line":
            fig = px.line(df, x=df.columns[0], y=df.columns[1] if len(df.columns) > 1 else None)
        elif chart_type == "scatter":
            fig = px.scatter(df, x=df.columns[0], y=df.columns[1] if len(df.columns) > 1 else None)
        elif chart_type == "pie":
            fig = px.pie(df, names=df.columns[0], values=df.columns[1] if len(df.columns) > 1 else None)
        else:
            fig = px.bar(df, x=df.columns[0], y=df.columns[1] if len(df.columns) > 1 else None)
        
        fig.update_layout(template="plotly_white")
        return fig
    
    except Exception as e:
        return None

def detect_chart_type(df):
    """Auto-detect best chart type"""
    if len(df.columns) == 2:
        return "bar"
    elif len(df.columns) >= 3:
        return "scatter"
    else:
        return "bar"
