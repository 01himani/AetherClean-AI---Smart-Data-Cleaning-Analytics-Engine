import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Custom professional color palettes
PRIMARY_COLOR = "#6366f1"  # Indigo
SECONDARY_COLOR = "#a855f7" # Purple
ACCENT_COLOR = "#ec4899"    # Pink
SEQUENTIAL_SCALE = ["#6366f1", "#818cf8", "#a855f7", "#c084fc", "#ec4899", "#f472b6"]

def make_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """
    Generates a premium interactive correlation heatmap for numerical columns.
    """
    # Select numeric columns
    numeric_df = df.select_dtypes(include=[np.number])
    
    if numeric_df.shape[1] < 2:
        # Not enough numeric columns
        fig = go.Figure()
        fig.add_annotation(
            text="At least two numerical columns are required for a correlation analysis.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=14, color="#9ca3af")
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        return fig
        
    corr_matrix = numeric_df.corr()
    
    # Beautiful diverging scale
    fig = px.imshow(
        corr_matrix,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu",
        zmin=-1.0,
        zmax=1.0,
        labels=dict(color="Correlation")
    )
    
    fig.update_layout(
        title={
            'text': "Numerical Correlation Matrix",
            'y': 0.95, 'x': 0.5, 'xanchor': 'center', 'yanchor': 'top',
            'font': {'size': 18, 'family': 'Outfit', 'color': '#f3f4f6'}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d1d5db"),
        coloraxis_colorbar=dict(
            title="Correlation",
            thicknessmode="pixels", thickness=15,
            lenmode="fraction", len=0.8
        ),
        margin=dict(t=80, b=40, l=40, r=40)
    )
    
    return fig

def make_missing_values_heatmap(df: pd.DataFrame) -> go.Figure:
    """
    Generates a matrix plot showing the distribution of missing values across rows.
    """
    if df.isna().sum().sum() == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="Hooray! No missing values found in this dataset.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#10b981", family="Outfit")
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        return fig
        
    # We create a binary matrix: 1 for missing, 0 for present
    isna_matrix = df.isna().astype(int)
    
    # Custom binary color scale: dark navy for present, vibrant hot pink for missing
    fig = px.imshow(
        isna_matrix,
        aspect="auto",
        color_continuous_scale=[[0, "rgba(99,102,241,0.05)"], [1, "#ec4899"]],
        labels=dict(color="Status")
    )
    
    # Customize tick labels and colorbar
    fig.update_layout(
        title={
            'text': "Missing Value Distribution Matrix (Hot Pink = Missing)",
            'y': 0.95, 'x': 0.5, 'xanchor': 'center', 'yanchor': 'top',
            'font': {'size': 16, 'family': 'Outfit', 'color': '#f3f4f6'}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d1d5db"),
        margin=dict(t=80, b=40, l=40, r=40)
    )
    
    fig.update_coloraxes(showscale=False)
    fig.update_yaxes(title="Row Index")
    fig.update_xaxes(title="Column Name")
    
    return fig

def make_missing_values_bar(df: pd.DataFrame) -> go.Figure:
    """
    Bar chart showing the number of missing values per column.
    """
    null_counts = df.isna().sum()
    null_df = pd.DataFrame({
        "Column": null_counts.index,
        "Missing Count": null_counts.values,
        "Percentage": (null_counts.values / len(df) * 100) if len(df) > 0 else 0
    })
    # Filter to only columns with nulls
    null_df = null_df[null_df["Missing Count"] > 0].sort_values(by="Missing Count", ascending=False)
    
    if len(null_df) == 0:
        return None
        
    fig = px.bar(
        null_df,
        x="Column",
        y="Missing Count",
        text="Missing Count",
        color="Missing Count",
        color_continuous_scale="Purples",
        hover_data=["Percentage"]
    )
    
    fig.update_layout(
        title={
            'text': "Missing Values Count by Column",
            'font': {'size': 16, 'family': 'Outfit', 'color': '#f3f4f6'}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d1d5db"),
        margin=dict(t=50, b=40, l=40, r=40),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
    )
    
    fig.update_coloraxes(showscale=False)
    fig.update_traces(textposition='outside')
    
    return fig

def build_custom_chart(df: pd.DataFrame, chart_type: str, x_col: str, y_col: str = None, color_col: str = None, title: str = "") -> go.Figure:
    """
    Builds a premium, custom interactive chart based on user choices.
    """
    fig = go.Figure()
    
    # Fallbacks if columns are not selected
    if not x_col:
        fig.add_annotation(text="Please select at least an X-axis column.", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="#9ca3af"))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig
        
    try:
        color_kwargs = {"color": color_col} if color_col and color_col != "None" else {}
        
        # Color palettes override
        color_scale_kwargs = {}
        if not color_col or color_col == "None":
            color_scale_kwargs = {"color_discrete_sequence": [PRIMARY_COLOR]}
        else:
            color_scale_kwargs = {"color_discrete_sequence": SEQUENTIAL_SCALE}
            
        if chart_type == "Scatter Plot":
            fig = px.scatter(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs, hover_data=df.columns)
            
        elif chart_type == "Bar Chart":
            # For bar chart, we can offer to plot raw or aggregate.
            # Express plots raw rows unless grouped. Let's do raw row plotting or automatic aggregation if x_col is categorical.
            fig = px.bar(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs)
            
        elif chart_type == "Line Chart":
            fig = px.line(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs)
            
        elif chart_type == "Area Chart":
            fig = px.area(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs)
            
        elif chart_type == "Histogram":
            fig = px.histogram(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs, nbins=30, marginal="box")
            
        elif chart_type == "Box Plot":
            fig = px.box(df, x=x_col, y=y_col, **color_kwargs, **color_scale_kwargs)
            
        # Refined custom styling
        fig.update_layout(
            title={
                'text': title if title else f"{chart_type}: {x_col} vs {y_col}" if y_col else f"{chart_type} of {x_col}",
                'y': 0.95, 'x': 0.5, 'xanchor': 'center', 'yanchor': 'top',
                'font': {'size': 18, 'family': 'Outfit', 'color': '#f3f4f6'}
            },
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#d1d5db"),
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                zerolinecolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.1)"
            ),
            yaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                zerolinecolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.1)"
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                bordercolor="rgba(255,255,255,0.05)"
            ),
            margin=dict(t=80, b=50, l=50, r=50)
        )
        
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error generating chart: {str(e)}",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
            font=dict(size=14, color="#ef4444")
        )
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        
    return fig
