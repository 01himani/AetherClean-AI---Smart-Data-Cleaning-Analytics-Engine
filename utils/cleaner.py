import pandas as pd
import numpy as np
import re

def clean_whitespaces(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trims leading and trailing whitespaces in all string columns of the dataframe.
    """
    df_cleaned = df.copy()
    for col in df_cleaned.columns:
        if pd.api.types.is_string_dtype(df_cleaned[col]):
            try:
                df_cleaned[col] = df_cleaned[col].str.strip()
            except:
                pass
    return df_cleaned

def standardize_column_names(df: pd.DataFrame, casing: str = "snake_case") -> pd.DataFrame:
    """
    Standardizes column headers to different casings:
    - 'snake_case': lowercase with underscores
    - 'lowercase': all lowercase
    - 'uppercase': all uppercase
    - 'capitalized': first letter capitalized
    """
    df_cleaned = df.copy()
    new_names = []
    
    for col in df_cleaned.columns:
        col_str = str(col).strip()
        if casing == "snake_case":
            # Replace spaces and special characters with underscore
            s = re.sub(r'[\s\-]+', '_', col_str)
            s = re.sub(r'[^a-zA-Z0-9_]', '', s)
            s = s.lower()
            # Remove multiple underscores
            s = re.sub(r'_+', '_', s)
            s = s.strip('_')
            new_names.append(s)
        elif casing == "lowercase":
            new_names.append(col_str.lower())
        elif casing == "uppercase":
            new_names.append(col_str.upper())
        elif casing == "capitalized":
            new_names.append(col_str.capitalize())
        else:
            new_names.append(col_str)
            
    df_cleaned.columns = new_names
    return df_cleaned

def remove_duplicates(df: pd.DataFrame, keep: str = 'first') -> pd.DataFrame:
    """
    Removes duplicate rows from the dataframe.
    """
    return df.drop_duplicates(keep=keep)

def auto_standardize_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Attempts to identify columns containing date/time strings and parses them
    to standard pandas Datetime objects.
    """
    df_cleaned = df.copy()
    
    for col in df_cleaned.columns:
        # Skip columns already of datetime type
        if pd.api.types.is_datetime64_any_dtype(df_cleaned[col]):
            continue
            
        # Only check string/object columns
        if pd.api.types.is_string_dtype(df_cleaned[col]):
            # Get non-null values
            non_nulls = df_cleaned[col].dropna()
            if len(non_nulls) == 0:
                continue
                
            # Filter out numeric sequences or pure numbers that aren't dates
            sample_str = str(non_nulls.iloc[0])
            if sample_str.isdigit() and len(sample_str) != 4 and len(sample_str) != 8:
                continue
                
            # Quick check if it matches basic date patterns (contains /, -, or space)
            if any(char in sample_str for char in ['/', '-', ':', ' ']) or any(month in sample_str.lower() for month in ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']):
                try:
                    # Attempt datetime parsing
                    parsed = pd.to_datetime(non_nulls.head(20), errors='coerce')
                    # If more than 75% of non-null samples parsed successfully, convert the whole column
                    if parsed.notna().sum() / len(parsed) >= 0.75:
                        df_cleaned[col] = pd.to_datetime(df_cleaned[col], errors='coerce')
                except:
                    pass
                    
    return df_cleaned

def impute_column(df: pd.DataFrame, col_name: str, strategy: str, constant_value = None) -> pd.DataFrame:
    """
    Imputes missing values in a column based on a selected strategy.
    Strategies:
    - 'mean': Fill with numerical mean
    - 'median': Fill with numerical median
    - 'mode': Fill with column mode (most frequent value)
    - 'constant': Fill with user provided value
    - 'ffill': Forward fill values
    - 'bfill': Backward fill values
    - 'interpolate': Linear interpolation
    - 'random_sample': Random sample from existing non-null values
    - 'zero': Fill with numerical 0
    - 'min': Fill with numerical minimum
    - 'max': Fill with numerical maximum
    - 'missing_placeholder': Fill with a standard text placeholder ("Missing")
    """
    df_cleaned = df.copy()
    
    if strategy == 'mean':
        fill_val = df_cleaned[col_name].mean()
        df_cleaned[col_name] = df_cleaned[col_name].fillna(fill_val)
    elif strategy == 'median':
        fill_val = df_cleaned[col_name].median()
        df_cleaned[col_name] = df_cleaned[col_name].fillna(fill_val)
    elif strategy == 'mode':
        mode_series = df_cleaned[col_name].mode()
        if len(mode_series) > 0:
            df_cleaned[col_name] = df_cleaned[col_name].fillna(mode_series[0])
    elif strategy == 'constant':
        # Cast constant value to match the column type if possible
        val = constant_value
        if pd.api.types.is_numeric_dtype(df_cleaned[col_name]):
            try:
                val = float(val) if '.' in str(val) else int(val)
            except:
                pass
        df_cleaned[col_name] = df_cleaned[col_name].fillna(val)
    elif strategy == 'ffill':
        df_cleaned[col_name] = df_cleaned[col_name].ffill()
    elif strategy == 'bfill':
        df_cleaned[col_name] = df_cleaned[col_name].bfill()
    elif strategy == 'interpolate':
        # If it is not numeric, check if there is a prefix/suffix pattern (e.g. EMP-1001)
        if not pd.api.types.is_numeric_dtype(df_cleaned[col_name]):
            prefixes = []
            suffixes = []
            numbers = []
            has_pattern = False
            
            for val in df_cleaned[col_name]:
                if pd.notna(val) and str(val).strip() != "":
                    s = str(val).strip()
                    # Match alphanumeric pattern: letters-digits-letters
                    match = re.search(r'^(\D*)(\d+)(\D*)$', s)
                    if match:
                        prefixes.append(match.group(1))
                        numbers.append(float(match.group(2)))
                        suffixes.append(match.group(3))
                        has_pattern = True
                    else:
                        numbers.append(np.nan)
                else:
                    numbers.append(np.nan)
            
            if has_pattern and len(numbers) > 0 and any(pd.notna(x) for x in numbers):
                # Find the most common prefix and suffix
                common_prefix = max(set(prefixes), key=prefixes.count) if len(prefixes) > 0 else ""
                common_suffix = max(set(suffixes), key=suffixes.count) if len(suffixes) > 0 else ""
                
                # Interpolate the numeric series
                num_series = pd.Series(numbers).interpolate(method='linear')
                
                # Reconstruct string series with prefix and suffix
                reconstructed = []
                for i, num in enumerate(num_series):
                    if pd.isna(num):
                        orig_val = df_cleaned[col_name].iloc[i]
                        reconstructed.append(orig_val if pd.notna(orig_val) else np.nan)
                    else:
                        val_str = str(int(round(num))) if num % 1 == 0 else f"{num:.2f}"
                        reconstructed.append(f"{common_prefix}{val_str}{common_suffix}")
                
                df_cleaned[col_name] = reconstructed
                
                # If there are no prefixes and no suffixes, cast to standard numeric type
                if common_prefix == "" and common_suffix == "":
                    try:
                        df_cleaned[col_name] = pd.to_numeric(df_cleaned[col_name], errors='raise')
                        # Round and cast to Int64 if they are integers
                        non_nulls = df_cleaned[col_name].dropna()
                        if len(non_nulls) > 0 and (non_nulls % 1 == 0).all():
                            df_cleaned[col_name] = df_cleaned[col_name].round().astype('Int64')
                    except:
                        pass
                return df_cleaned
            else:
                # Fallback to simple numeric coercion if no patterns matched
                try:
                    df_cleaned[col_name] = pd.to_numeric(df_cleaned[col_name], errors='coerce')
                except:
                    pass
        
        # Standard numeric interpolation
        df_cleaned[col_name] = df_cleaned[col_name].interpolate(method='linear')
        
        if pd.api.types.is_integer_dtype(df[col_name]):
            df_cleaned[col_name] = df_cleaned[col_name].round().astype(df[col_name].dtype)
        else:
            try:
                non_nulls = df_cleaned[col_name].dropna()
                if len(non_nulls) > 0 and (non_nulls % 1 == 0).all():
                    df_cleaned[col_name] = df_cleaned[col_name].round().astype('Int64')
            except:
                pass
    elif strategy == 'random_sample':
        non_null_values = df_cleaned[col_name].dropna()
        if len(non_null_values) > 0:
            null_count = df_cleaned[col_name].isna().sum()
            random_samples = np.random.choice(non_null_values, size=null_count, replace=True)
            null_indices = df_cleaned[df_cleaned[col_name].isna()].index
            fill_series = pd.Series(random_samples, index=null_indices)
            df_cleaned[col_name] = df_cleaned[col_name].fillna(fill_series)
    elif strategy == 'zero':
        df_cleaned[col_name] = df_cleaned[col_name].fillna(0)
    elif strategy == 'min':
        fill_val = df_cleaned[col_name].min()
        df_cleaned[col_name] = df_cleaned[col_name].fillna(fill_val)
    elif strategy == 'max':
        fill_val = df_cleaned[col_name].max()
        df_cleaned[col_name] = df_cleaned[col_name].fillna(fill_val)
    elif strategy == 'missing_placeholder':
        df_cleaned[col_name] = df_cleaned[col_name].fillna("Missing")
        
    return df_cleaned

def cast_column_type(df: pd.DataFrame, col_name: str, target_type: str) -> pd.DataFrame:
    """
    Casts a column to a specific target data type.
    """
    df_cleaned = df.copy()
    
    try:
        if target_type == 'Numeric (Float)':
            df_cleaned[col_name] = pd.to_numeric(df_cleaned[col_name], errors='coerce')
        elif target_type == 'Numeric (Integer)':
            df_cleaned[col_name] = pd.to_numeric(df_cleaned[col_name], errors='coerce').round().astype('Int64')
        elif target_type == 'String':
            # Avoid casting nulls to the string "nan"
            df_cleaned[col_name] = df_cleaned[col_name].apply(lambda x: str(x) if pd.notna(x) else x).astype(object)
        elif target_type == 'Categorical':
            df_cleaned[col_name] = df_cleaned[col_name].astype('category')
        elif target_type == 'Boolean':
            # Map standard strings to boolean values
            def to_bool(x):
                if pd.isna(x):
                    return x
                s = str(x).lower().strip()
                if s in ['true', '1', '1.0', 'yes', 'y']:
                    return True
                if s in ['false', '0', '0.0', 'no', 'n']:
                    return False
                return bool(x)
            df_cleaned[col_name] = df_cleaned[col_name].apply(to_bool).astype('boolean')
        elif target_type == 'Datetime':
            df_cleaned[col_name] = pd.to_datetime(df_cleaned[col_name], errors='coerce')
    except Exception as e:
        raise ValueError(f"Failed to cast {col_name} to {target_type}: {str(e)}")
        
    return df_cleaned

def execute_cleaning_pipeline(df: pd.DataFrame, options: dict) -> pd.DataFrame:
    """
    Executes a list of automatic cleaning procedures.
    """
    cleaned_df = df.copy()
    
    if options.get("remove_duplicates", False):
        cleaned_df = remove_duplicates(cleaned_df)
        
    if options.get("trim_whitespaces", False):
        cleaned_df = clean_whitespaces(cleaned_df)
        
    if options.get("standardize_dates", False):
        cleaned_df = auto_standardize_dates(cleaned_df)
        
    if options.get("standardize_columns", False):
        casing = options.get("column_casing", "snake_case")
        cleaned_df = standardize_column_names(cleaned_df, casing=casing)
        
    return cleaned_df
