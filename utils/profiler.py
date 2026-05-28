import pandas as pd
import numpy as np

def get_basic_metrics(df: pd.DataFrame) -> dict:
    """
    Returns a dictionary of high-level stats about the dataframe.
    """
    if df is None:
        return {}
    
    total_cells = df.size
    total_nulls = df.isna().sum().sum()
    null_percentage = (total_nulls / total_cells * 100) if total_cells > 0 else 0
    
    # Calculate duplicates
    duplicate_count = df.duplicated().sum()
    
    # Estimate memory footprint
    memory_usage_bytes = df.memory_usage(deep=True).sum()
    if memory_usage_bytes < 1024:
        memory_str = f"{memory_usage_bytes} B"
    elif memory_usage_bytes < 1024 * 1024:
        memory_str = f"{memory_usage_bytes / 1024:.1f} KB"
    else:
        memory_str = f"{memory_usage_bytes / (1024 * 1024):.1f} MB"
        
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "total_cells": total_cells,
        "null_count": total_nulls,
        "null_percentage": null_percentage,
        "duplicate_count": duplicate_count,
        "memory_usage": memory_str
    }

def detect_column_class(col: pd.Series) -> str:
    """
    Heuristically identifies semantic data class of a pandas Series.
    Classes: Numeric, Datetime, Categorical, Boolean, String
    """
    if col.dtype == 'bool' or (col.nunique() == 2 and col.dropna().isin([0, 1, '0', '1', 'True', 'False', 'true', 'false']).all()):
        return "Boolean"
    
    if pd.api.types.is_numeric_dtype(col):
        # Even if numeric, if cardinality is extremely low (< 5) and they are integers, it could be Categorical.
        # But we'll keep it as Numeric and let users toggle it.
        return "Numeric"
    
    # Check if it might be a datetime
    # We try converting to datetime (only on non-null values) to verify if it parses cleanly.
    # To be safe and fast, we check if the series name or content has dates or if it's already datetime.
    if pd.api.types.is_datetime64_any_dtype(col):
        return "Datetime"
    
    # If the column name or sample value looks like a date/time
    if "date" in str(col.name).lower() or "time" in str(col.name).lower():
        try:
            parsed = pd.to_datetime(col.dropna().head(10), errors='coerce')
            if not parsed.isna().all():
                return "Datetime"
        except:
            pass
            
    # Cardinality heuristic for Categorical vs String
    non_null_vals = col.dropna()
    if len(non_null_vals) > 0:
        unique_ratio = col.nunique() / len(non_null_vals)
        if col.nunique() < 50 or unique_ratio < 0.05:
            return "Categorical"
            
    return "String"

def generate_column_profile(df: pd.DataFrame) -> pd.DataFrame:
    """
    Creates a comprehensive column-by-column profile of the dataframe.
    """
    profile_data = []
    
    for col_name in df.columns:
        series = df[col_name]
        col_type = str(series.dtype)
        col_class = detect_column_class(series)
        
        missing_count = series.isna().sum()
        missing_pct = (missing_count / len(series) * 100) if len(series) > 0 else 0
        unique_count = series.nunique()
        
        # Get sample non-null value
        non_null_sample = series.dropna().iloc[0] if len(series.dropna()) > 0 else "N/A"
        
        # Format floating sample values nicely
        if isinstance(non_null_sample, float):
            non_null_sample = round(non_null_sample, 4)
            
        profile_data.append({
            "Column Name": col_name,
            "Pandas Type": col_type,
            "Detected Class": col_class,
            "Missing Count": missing_count,
            "Missing %": round(missing_pct, 2),
            "Unique Count": unique_count,
            "Sample Value": str(non_null_sample)
        })
        
    return pd.DataFrame(profile_data)

def get_column_stats(df: pd.DataFrame, col_name: str) -> dict:
    """
    Returns granular stats for a specific selected column based on its type.
    """
    series = df[col_name]
    missing_count = series.isna().sum()
    unique_count = series.nunique()
    
    stats = {
        "missing_count": missing_count,
        "unique_count": unique_count,
        "class": detect_column_class(series)
    }
    
    if pd.api.types.is_numeric_dtype(series):
        stats.update({
            "mean": series.mean(),
            "median": series.median(),
            "min": series.min(),
            "max": series.max(),
            "std": series.std()
        })
    else:
        value_counts = series.value_counts()
        if len(value_counts) > 0:
            stats.update({
                "top_value": value_counts.index[0],
                "top_freq": value_counts.iloc[0],
                "top_pct": (value_counts.iloc[0] / len(series.dropna()) * 100) if len(series.dropna()) > 0 else 0
            })
            
    return stats
