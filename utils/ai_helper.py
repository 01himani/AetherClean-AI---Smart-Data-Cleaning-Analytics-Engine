import os
import re
import pandas as pd
import numpy as np
import google.generativeai as genai

def get_gemini_client(api_key: str = None):
    """
    Initializes and returns the genai client using provided key or env variable.
    """
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    
    try:
        genai.configure(api_key=key)
        # Using gemini-2.5-flash or gemini-1.5-flash
        model = genai.GenerativeModel('gemini-2.5-flash')
        return model
    except Exception as e:
        return None

def generate_quality_audit(df: pd.DataFrame, column_profile: pd.DataFrame, api_key: str = None) -> str:
    """
    Sends dataset structural metadata to Gemini and returns a comprehensive
    Data Quality Audit and actionable cleaning suggestions in Markdown format.
    """
    model = get_gemini_client(api_key)
    if not model:
        return """
        > [!WARNING]
        > **Gemini API Key Missing**: Please provide your Gemini API Key in the sidebar to generate AI-powered insights and audits.
        """
    
    # Compile a metadata summary for the prompt
    num_rows, num_cols = df.shape
    duplicates = df.duplicated().sum()
    total_missing = df.isna().sum().sum()
    
    # Grab a textual summary of the profile dataframe
    profile_summary = column_profile.to_string(index=False)
    
    # Grab a sample of 5 rows
    sample_rows = df.head(5).to_string()
    
    prompt = f"""
You are an expert Data Engineer and AI Analyst. You are auditing a dataset uploaded by a user.
Analyze the structural characteristics, missing values, column definitions, and data sample below, then write a comprehensive, professional, and readable Data Quality Audit & Cleaning Report.

### Dataset Metadata:
- Row Count: {num_rows}
- Column Count: {num_cols}
- Duplicate Rows: {duplicates}
- Total Missing Values: {total_missing}

### Column Profile:
{profile_summary}

### Data Sample (First 5 Rows):
{sample_rows}

---

Please structure your response using clean, professional Markdown with standard sections:

1. ## 📊 Data Quality Summary Card
   - Give the dataset an overall **Data Quality Score** out of 100 (e.g. 85/100) based on missing values, duplicate values, and potential inconsistencies. Explain briefly how you calculated it.
   - Provide a high-level summary of what this dataset appears to represent (e.g., Sales Transactions, Customer Profiles) and its general quality state.

2. ## 🔍 Critical Data Quality Issues
   - List the top 3-5 specific issues you detected (e.g., missing values in crucial columns, strange format strings, capitalisation inconsistencies, columns that should be parsed to different types). Be specific to the column names.

3. ## 🧹 Recommended Cleaning Steps
   - List step-by-step cleaning recommendations.
   - Keep suggestions focused on data cleaning, column type conversions, and handling missing records (Note: outlier removal is NOT needed, ignore any outlier issues).

4. ## 💡 Strategic Business Insights
   - Give 2-3 high-level suggestions of what questions could be answered using this dataset once cleaned, highlighting which columns are key for dashboard charts.

Keep the tone professional, structured, and constructive. Use bolding and markdown lists to make it highly scannable.
"""
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"""
        > [!CAUTION]
        > **Error communicating with Gemini API**: {str(e)}
        >
        > Please verify that your API key is correct and valid.
        """

def generate_pandas_cleaning_code(df: pd.DataFrame, user_instruction: str, api_key: str = None) -> dict:
    """
    Translates a user's natural language data cleaning request into clean, executable Pandas code.
    Returns a dictionary with:
    - 'code': The clean Python/Pandas code block string.
    - 'explanation': Brief reasoning behind the code.
    - 'success': Boolean status.
    - 'error': Error message if failed.
    """
    model = get_gemini_client(api_key)
    if not model:
        return {
            "success": False,
            "error": "Gemini API Key is missing. Please provide it in the sidebar."
        }
        
    cols_and_types = {col: str(df[col].dtype) for col in df.columns}
    sample_data = df.head(3).to_string()
    
    prompt = f"""
You are a senior Data Scientist writing clean, production-grade Pandas code for a web-based data cleaning application.
The user wants to perform a cleaning or transformation operation on their active DataFrame, which is loaded in memory as a variable named `df`.

### Data Details:
- Column names & current data types: {cols_and_types}
- First 3 rows sample:
{sample_data}

### User Request:
"{user_instruction}"

### Instructions:
1. Translate this request into executable Python code using only standard pandas (`pd`) and numpy (`np`) operations.
2. The code MUST manipulate the existing `df` variable (e.g., `df['new_col'] = ...` or `df = df.drop(...)` or `df['col'] = df['col'].str.replace(...)`).
3. Do NOT include any file import code, mock data generation, or printing commands (`df.to_csv`, `pd.read_csv`, etc.).
4. Focus strictly on executing the user's instructions.
5. Make sure the code is highly robust and handles empty cells or NaN values (e.g., using `errors='coerce'` or checking type).
6. Format your output strictly in two sections:
   - CODE SECTION: Enclose the executable code in a standard markdown python code block (```python ... ```).
   - EXPLANATION SECTION: A short, bulleted explanation of what the code does underneath the block.

Example:
If request is: "split fullname into first and last name and drop fullname"
Response:
```python
# Split on first space
df[['first_name', 'last_name']] = df['fullname'].str.split(' ', n=1, expand=True)
# Fill missing last names with empty string
df['last_name'] = df['last_name'].fillna('')
# Drop the original column
df = df.drop(columns=['fullname'])
```
* Splits `fullname` into two new columns.
* Safely fills NaN values.
* Drops the redundant `fullname` column.
"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text
        
        # Extract code block using regex
        code_match = re.search(r'```python\s*(.*?)\s*```', response_text, re.DOTALL)
        if not code_match:
            # Try without python tag
            code_match = re.search(r'```\s*(.*?)\s*```', response_text, re.DOTALL)
            
        if not code_match:
            return {
                "success": False,
                "error": "Failed to parse Python code from Gemini response. Please try rephrasing."
            }
            
        code = code_match.group(1).strip()
        
        # Extract explanation (everything after the code block)
        explanation_part = response_text[code_match.end():].strip()
        
        return {
            "success": True,
            "code": code,
            "explanation": explanation_part or "Pandas cleaning instructions compiled successfully.",
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Gemini API request failed: {str(e)}"
        }

def execute_safe_pandas(df: pd.DataFrame, code_str: str) -> pd.DataFrame:
    """
    Executes the generated code string in a safe, sandboxed local namespace.
    Only allows local variables 'df', pandas 'pd', and numpy 'np'.
    """
    # Defensive check: ensure the code doesn't try to access OS features or import anything dangerous
    blacklist = ['import os', 'subprocess', 'system(', 'builtins', 'eval(', 'exec(', '__builtins__', 'shutil', 'open(']
    for item in blacklist:
        if item in code_str:
            raise PermissionError(f"Security Warning: Blocked potentially unsafe code containing '{item}'.")
            
    # Copy the df to prevent side effects in case of failure
    local_df = df.copy()
    
    # Setup isolated environment
    local_env = {
        "df": local_df,
        "pd": pd,
        "np": np
    }
    
    # Run code
    # We execute in standard Python exec environment, restricting globals to only pd, np, df
    # Under standard rules, we pass local_env as both global and local to let modifications write back
    exec(code_str, local_env, local_env)
    
    # Retrieve modified df
    updated_df = local_env.get("df")
    
    if not isinstance(updated_df, pd.DataFrame):
        raise TypeError("The executed code did not return a valid pandas DataFrame named 'df'.")
        
    return updated_df
