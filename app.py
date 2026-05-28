import io
import os
import pandas as pd
import numpy as np
import streamlit as st
from dotenv import load_dotenv

# Import our utilities
from utils import styles, profiler, cleaner, visualizer, ai_helper

# Load environment variables
load_dotenv()

# Set up page configurations
st.set_page_config(
    page_title="AetherClean AI - Smart Data Cleaning & Analytics",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject our custom premium styling
styles.inject_custom_css()

# ==========================================================
# Session State Initialization
# ==========================================================
if "raw_df" not in st.session_state:
    st.session_state["raw_df"] = None  # Holds original uploaded file
if "df" not in st.session_state:
    st.session_state["df"] = None      # Active/Cleaned DataFrame
if "history" not in st.session_state:
    st.session_state["history"] = []   # Undo history stack
if "api_key" not in st.session_state:
    st.session_state["api_key"] = ""
if "ai_audit_report" not in st.session_state:
    st.session_state["ai_audit_report"] = None

# Helper to save state before modification (for Undo)
def push_history():
    if st.session_state["df"] is not None:
        # Keep stack size bounded to 10 to conserve memory
        if len(st.session_state["history"]) >= 10:
            st.session_state["history"].pop(0)
        st.session_state["history"].append(st.session_state["df"].copy())

def undo_last_action():
    if len(st.session_state["history"]) > 0:
        st.session_state["df"] = st.session_state["history"].pop()
        st.success("Previous operation undone successfully!")
    else:
        st.warning("No operations left to undo.")

def reset_dataset():
    st.session_state["df"] = st.session_state["raw_df"].copy() if st.session_state["raw_df"] is not None else None
    st.session_state["history"] = []
    st.session_state["ai_audit_report"] = None
    st.info("Dataset reset to original upload state.")

# Generates sample messy data for user to try immediately
def load_sample_data():
    data = {
        "Transaction ID": [1001, 1002, 1003, 1004, 1004, 1005, 1006, 1007, 1008, 1009],
        "Customer Name": ["  Alice Smith ", "bob Jones", "Charlie Brown", "Diana Prince", "Diana Prince", "evan wright", "Fiona Gallagher", None, "Hannah Abbott", "Ian Malcolm"],
        "Age": [25.0, 34.0, None, 29.0, 29.0, 42.0, 150.0, 31.0, None, 45.0],
        "Amount Spent": ["$120.50", "45.00", "$320.00", "invalid_num", "invalid_num", "$1,050.25", "75.50", "$12.00", "$99.99", "$250.00"],
        "Purchase Date": ["2026/05/10", "2026-05-11", "05-12-2026", "2026/05/13", "2026/05/13", "May 14, 2026", None, "2026/05/16", "2026-05-17", "2026/05/18"],
        "Loyalty Member": ["Yes", "no", "Yes", "TRUE", "TRUE", "yes", "No", "yes", "no", None],
        "Notes": ["Refunded", "Late delivery", "Perfect", "Repeated purchase", "Repeated purchase", "VIP", "Needs followup", None, "Gift item", "Regular"]
    }
    df_sample = pd.DataFrame(data)
    st.session_state["raw_df"] = df_sample.copy()
    st.session_state["df"] = df_sample.copy()
    st.session_state["history"] = []
    st.session_state["ai_audit_report"] = None
    st.session_state["last_file_name"] = "__sample_data__"
    st.toast("⚡ Loaded a messy mock dataset! Head to the tabs to start profiling & cleaning.")

# ==========================================================
# Sidebar Layout
# ==========================================================
with st.sidebar:
    st.markdown('<div style="text-align: center; margin-bottom: 1.5rem;"><h1 style="color: #6366f1; margin: 0; font-size: 2.2rem; font-family: Outfit;">⚡ AetherClean</h1><p style="color: #9ca3af; font-size: 0.85rem; margin-top: 0;">AI-POWERED DATA ENGINE</p></div>', unsafe_allow_html=True)
    
    st.markdown("### 📤 Upload Dataset")
    uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx", "xls"], label_visibility="collapsed")
    
    if uploaded_file is not None:
        try:
            # We want to load once and not re-read on every render unless file changed
            file_name = uploaded_file.name
            if "last_file_name" not in st.session_state or st.session_state["last_file_name"] != file_name:
                if file_name.endswith('.csv'):
                    df_loaded = pd.read_csv(uploaded_file)
                else:
                    df_loaded = pd.read_excel(uploaded_file)
                
                st.session_state["raw_df"] = df_loaded.copy()
                st.session_state["df"] = df_loaded.copy()
                st.session_state["history"] = []
                st.session_state["ai_audit_report"] = None
                st.session_state["last_file_name"] = file_name
                st.toast(f"✅ Loaded {file_name} successfully!")
        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
    else:
        # If the file uploader is cleared but we had a file loaded previously, clear state and refresh
        if "last_file_name" in st.session_state and st.session_state["last_file_name"] is not None and st.session_state["last_file_name"] != "__sample_data__":
            st.session_state["raw_df"] = None
            st.session_state["df"] = None
            st.session_state["history"] = []
            st.session_state["ai_audit_report"] = None
            st.session_state["last_file_name"] = None
            st.toast("🗑️ File removed successfully!")
            st.rerun()
            
    # Sample Data Trigger
    if st.session_state["df"] is None:
        st.markdown('<p style="color: #9ca3af; font-size: 0.85rem; text-align: center; margin-top: 1rem;">No dataset loaded yet. Try our ready-made dirty test file:</p>', unsafe_allow_html=True)
        if st.button("🚀 Load Messy Sample Data", use_container_width=True):
            load_sample_data()
            
    st.markdown("---")
    
    # AI configuration
    st.markdown("### 🔑 Gemini AI Setup")
    api_key_input = st.text_input(
        "Gemini API Key", 
        type="password", 
        placeholder="Paste API Key here...",
        value=os.environ.get("GEMINI_API_KEY", st.session_state["api_key"]),
        help="Paste your Gemini API key to enable data audits and custom smart cleaning."
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input
        
    st.markdown("---")
    
    # Active Operations Panel
    st.markdown("### 🛠️ Active Operations")
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        undo_disabled = len(st.session_state["history"]) == 0
        if st.button("↩️ Undo", disabled=undo_disabled, use_container_width=True, help="Undo the last data operation"):
            undo_last_action()
            st.rerun()
    with col_u2:
        if st.button("🔄 Reset", disabled=st.session_state["df"] is None, use_container_width=True, help="Reset to original uploaded data"):
            reset_dataset()
            st.rerun()
            
    if not undo_disabled:
        st.markdown(f'<p style="font-size: 0.8rem; color: #818cf8; text-align: center; margin-top: 0.25rem;">{len(st.session_state["history"])} action(s) in history stack</p>', unsafe_allow_html=True)

# ==========================================================
# Main Content & Header
# ==========================================================
st.markdown('<div class="premium-title">AetherClean AI</div>', unsafe_allow_html=True)
st.markdown('<div class="premium-subtitle">Your intelligent, glassmorphic analytics command center for automatic data restructuring, cleaning, and reporting.</div>', unsafe_allow_html=True)

# Main Application Logic
if st.session_state["df"] is None:
    # Beautiful welcome screen when no data is uploaded
    st.markdown("""
    <div class="css-card" style="text-align: center; padding: 3rem 2rem; border-color: rgba(99, 102, 241, 0.2);">
        <h2 style="font-size: 2rem; margin-bottom: 1rem; color: #f3f4f6;">Welcome to AetherClean AI 🧹</h2>
        <p style="color: #9ca3af; max-width: 700px; margin: 0 auto 2.5rem; font-size: 1.05rem; line-height: 1.6;">
            A professional utility designed to transform messy datasets into analysis-ready repositories. 
            Automate format conversions, profile null spaces, inspect schema definitions, and direct operations using conversational artificial intelligence.
        </p>
        <div style="display: flex; justify-content: center; gap: 1.5rem; flex-wrap: wrap;">
            <div style="background: rgba(99,102,241,0.08); border: 1px solid rgba(99,102,241,0.2); padding: 1.25rem; border-radius: 12px; width: 220px; text-align: left;">
                <h4 style="margin: 0 0 0.5rem 0; color: #818cf8;">📊 Profile Instantly</h4>
                <p style="margin: 0; font-size: 0.85rem; color: #9ca3af;">Analyze structure, missing values, duplicates, and memory stats on the fly.</p>
            </div>
            <div style="background: rgba(168,85,247,0.08); border: 1px solid rgba(168,85,247,0.2); padding: 1.25rem; border-radius: 12px; width: 220px; text-align: left;">
                <h4 style="margin: 0 0 0.5rem 0; color: #c084fc;">🧼 Clean & Structure</h4>
                <p style="margin: 0; font-size: 0.85rem; color: #9ca3af;">Standardize fields, drop duplicate rows, fill missing cells, and cast categories.</p>
            </div>
            <div style="background: rgba(236,72,153,0.08); border: 1px solid rgba(236,72,153,0.2); padding: 1.25rem; border-radius: 12px; width: 220px; text-align: left;">
                <h4 style="margin: 0 0 0.5rem 0; color: #ec4899;">🤖 Ask Gemini AI</h4>
                <p style="margin: 0; font-size: 0.85rem; color: #9ca3af;">Obtain structural quality ratings and instruct complex transformations in plain English.</p>
            </div>
        </div>
        <p style="color: #9ca3af; margin-top: 3rem; font-size: 0.9rem;">
            To get started, drag and drop a <b>CSV</b> or <b>Excel</b> file into the sidebar, or load our pre-made messy file to explore the capabilities.
        </p>
    </div>
    """, unsafe_allow_html=True)
else:
    # Dataset is loaded, set up the Tabs
    tab_profile, tab_clean, tab_ai, tab_visual, tab_export = st.tabs([
        "📊 Data Profiler",
        "🧹 Clean & Impute",
        "🤖 AI Assistant",
        "📈 Visual Dashboard",
        "💾 Export Center"
    ])
    
    # Pre-calculate active statistics for tabs
    active_df = st.session_state["df"]
    metrics = profiler.get_basic_metrics(active_df)
    col_profile = profiler.generate_column_profile(active_df)
    
    # --------------------------------=========================
    # TAB 1: DATA PROFILER
    # --------------------------------=========================
    with tab_profile:
        st.markdown('<div class="section-header"><h4>Dataset High-Level Metrics</h4></div>', unsafe_allow_html=True)
        
        # Display elegant glassmorphic KPIs
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        
        with col_m1:
            st.markdown(f"""
            <div class="css-card">
                <div class="metric-container">
                    <div>
                        <div class="metric-label">Total Rows</div>
                        <div class="metric-value">{metrics['rows']:,}</div>
                    </div>
                    <span style="font-size: 2rem;">📋</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m2:
            st.markdown(f"""
            <div class="css-card">
                <div class="metric-container">
                    <div>
                        <div class="metric-label">Columns</div>
                        <div class="metric-value">{metrics['columns']:,}</div>
                    </div>
                    <span style="font-size: 2rem;">📐</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m3:
            # Color code null rates
            color = "#10b981" if metrics['null_percentage'] == 0 else "#fbbf24" if metrics['null_percentage'] < 10 else "#f87171"
            st.markdown(f"""
            <div class="css-card">
                <div class="metric-container">
                    <div>
                        <div class="metric-label">Missing Values</div>
                        <div class="metric-value" style="color: {color};">{metrics['null_percentage']:.2f}%</div>
                        <div style="font-size: 0.75rem; color: #9ca3af; margin-top: 0.1rem;">{metrics['null_count']:,} total null cells</div>
                    </div>
                    <span style="font-size: 2rem;">🕳️</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m4:
            color = "#10b981" if metrics['duplicate_count'] == 0 else "#f87171"
            st.markdown(f"""
            <div class="css-card">
                <div class="metric-container">
                    <div>
                        <div class="metric-label">Duplicate Rows</div>
                        <div class="metric-value" style="color: {color};">{metrics['duplicate_count']:,}</div>
                        <div style="font-size: 0.75rem; color: #9ca3af; margin-top: 0.1rem;">Memory: {metrics['memory_usage']}</div>
                    </div>
                    <span style="font-size: 2rem;">👥</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown('<div class="section-header"><h4>Interactive Column Schema Profile</h4></div>', unsafe_allow_html=True)
        st.markdown("This summary shows the pandas data type, automatically detected semantic class, missing percentages, and cardinality counts.")
        st.dataframe(col_profile, use_container_width=True, hide_index=True)
        
        st.markdown('<div class="section-header"><h4>Raw Dataset Explorer</h4></div>', unsafe_allow_html=True)
        st.markdown("Showing the first 100 rows of your dataset. Click column headers to sort instantly.")
        st.dataframe(active_df.head(100), use_container_width=True)
        
    # --------------------------------=========================
    # TAB 2: CLEAN & IMPUTE
    # --------------------------------=========================
    with tab_clean:
        col_c1, col_c2 = st.columns([1, 1.2])
        
        with col_c1:
            st.markdown('<div class="section-header"><h4>⚙️ Automated Pipelines</h4></div>', unsafe_allow_html=True)
            st.markdown("Execute standard clean-up scripts on the entire dataset in one click.")
            
            with st.container(border=True):
                opt_dup = st.checkbox("Remove exact duplicate rows", value=True, help="Identifies and purges completely duplicate rows, keeping the first instance.")
                opt_space = st.checkbox("Trim whitespaces in text columns", value=True, help="Clears leading/trailing spaces from text cells.")
                opt_date = st.checkbox("Auto-standardize date columns", value=True, help="Finds columns with dates (e.g. 2026/05/10 or May 12, 2026) and converts them to datetime format.")
                opt_case = st.checkbox("Standardize column headers casing", value=False, help="Forces column headers to follow a standardized format.")
                
                casing_choice = "snake_case"
                if opt_case:
                    casing_choice = st.selectbox(
                        "Casing scheme", 
                        options=["snake_case", "lowercase", "uppercase", "capitalized"],
                        index=0
                    )
                
                if st.button("🚀 Run Auto-Clean Pipeline", use_container_width=True):
                    push_history()
                    pipeline_opts = {
                        "remove_duplicates": opt_dup,
                        "trim_whitespaces": opt_space,
                        "standardize_dates": opt_date,
                        "standardize_columns": opt_case,
                        "column_casing": casing_choice
                    }
                    st.session_state["df"] = cleaner.execute_cleaning_pipeline(active_df, pipeline_opts)
                    st.toast("⚡ Auto-Clean pipeline successfully executed!")
                    st.rerun()
            
            st.markdown('<div class="section-header"><h4>❌ Column Removal & Renaming</h4></div>', unsafe_allow_html=True)
            with st.container(border=True):
                col_to_mod = st.selectbox("Select column to modify", options=active_df.columns, key="col_mod_select")
                
                col_btn_1, col_btn_2 = st.columns(2)
                with col_btn_1:
                    new_col_name = st.text_input("New Name", placeholder="Type new name...", key="new_name_input")
                    if st.button("📝 Rename Column", use_container_width=True, disabled=not new_col_name.strip()):
                        push_history()
                        st.session_state["df"] = active_df.rename(columns={col_to_mod: new_col_name.strip()})
                        st.toast(f"Renamed column '{col_to_mod}' to '{new_col_name.strip()}'")
                        st.rerun()
                with col_btn_2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️ Drop Selected Column", use_container_width=True, type="secondary"):
                        push_history()
                        st.session_state["df"] = active_df.drop(columns=[col_to_mod])
                        st.toast(f"Dropped column '{col_to_mod}'")
                        st.rerun()

        with col_c2:
            st.markdown('<div class="section-header"><h4>🩹 Value Imputation (Null Resolution)</h4></div>', unsafe_allow_html=True)
            st.markdown("Locate and substitute missing values per column.")
            
            with st.container(border=True):
                # We filter to columns that actually have missing values for easier UX
                null_cols = [c for c in active_df.columns if active_df[c].isna().sum() > 0]
                if len(null_cols) == 0:
                    st.success("🎉 Excellent! No missing values found in your dataset.")
                else:
                    col_imp = st.selectbox("Column to Impute", options=null_cols)
                    null_c = active_df[col_imp].isna().sum()
                    st.markdown(f"**Missing values in this column:** `{null_c}` ({null_c / len(active_df) * 100:.1f}%)")
                    
                    # Choose strategy
                    is_numeric = pd.api.types.is_numeric_dtype(active_df[col_imp])
                    
                    if is_numeric:
                        available_strategies = ["mean", "median", "mode", "interpolate", "random_sample", "zero", "min", "max", "constant", "ffill", "bfill"]
                    else:
                        available_strategies = ["mode", "interpolate", "missing_placeholder", "random_sample", "constant", "ffill", "bfill"]
                        
                    strategy = st.selectbox("Imputation Strategy", options=available_strategies)
                    
                    constant_val = None
                    if strategy == "constant":
                        constant_val = st.text_input("Constant Value to Fill", placeholder="Enter value...")
                        
                    if st.button("🩹 Apply Imputation", use_container_width=True):
                        if strategy == "constant" and not constant_val:
                            st.warning("Please specify a constant value to fill.")
                        else:
                            push_history()
                            st.session_state["df"] = cleaner.impute_column(active_df, col_imp, strategy, constant_val)
                            st.toast(f"Imputed missing cells in '{col_imp}' using {strategy}!")
                            st.rerun()
                            
            st.markdown('<div class="section-header"><h4>⚙️ Explicit Column Type Casting</h4></div>', unsafe_allow_html=True)
            st.markdown("Force data types manually to prevent calculation discrepancies.")
            
            with st.container(border=True):
                col_cast = st.selectbox("Column to Cast", options=active_df.columns, key="col_cast_select")
                curr_type = str(active_df[col_cast].dtype)
                st.markdown(f"**Current type:** `{curr_type}`")
                
                target_type = st.selectbox(
                    "Target Type", 
                    options=["Numeric (Float)", "Numeric (Integer)", "String", "Categorical", "Boolean", "Datetime"]
                )
                
                if st.button("⚙️ Convert Type", use_container_width=True):
                    push_history()
                    try:
                        st.session_state["df"] = cleaner.cast_column_type(active_df, col_cast, target_type)
                        st.toast(f"Successfully converted '{col_cast}' to {target_type}!")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Conversion failed: {str(ex)}")

    # --------------------------------=========================
    # TAB 3: AI ASSISTANT (GEMINI)
    # --------------------------------=========================
    with tab_ai:
        if not st.session_state["api_key"]:
            st.markdown("""
            <div class="css-card" style="text-align: center; border-color: rgba(245, 158, 11, 0.3);">
                <h3 style="color: #fbbf24; margin-bottom: 0.5rem;">🔑 Gemini API Key Required</h3>
                <p style="color: #9ca3af; font-size: 0.95rem; max-width: 600px; margin: 0 auto 1.5rem;">
                    To unlock automatic data audits, quality ratings, and natural-language data commands, 
                    please enter a valid Gemini API Key in the sidebar input box.
                </p>
                <a href="https://aistudio.google.com/" target="_blank" style="text-decoration: none;">
                    <button style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); padding: 0.5rem 1rem; border-radius: 8px; font-weight: 600; cursor: pointer;">
                        Get API Key from Google AI Studio ↗
                    </button>
                </a>
            </div>
            """, unsafe_allow_html=True)
        else:
            col_ai1, col_ai2 = st.columns([1, 1])
            
            with col_ai1:
                st.markdown('<div class="section-header"><h4>📋 AI-Generated Quality Audit</h4></div>', unsafe_allow_html=True)
                st.markdown("Let Gemini inspect the entire schema and produce a professional data quality assessment.")
                
                if st.button("🤖 Generate Quality Audit", use_container_width=True, type="primary"):
                    with st.spinner("Analyzing dataset profile and sample rows with Gemini..."):
                        audit_md = ai_helper.generate_quality_audit(active_df, col_profile, st.session_state["api_key"])
                        st.session_state["ai_audit_report"] = audit_md
                
                if st.session_state["ai_audit_report"]:
                    st.markdown('<div class="css-card" style="background: rgba(255,255,255,0.015); max-height: 600px; overflow-y: auto;">' + st.session_state["ai_audit_report"] + '</div>', unsafe_allow_html=True)

            with col_ai2:
                st.markdown('<div class="section-header"><h4>💬 Natural Language Cleaner</h4></div>', unsafe_allow_html=True)
                st.markdown("Instruct Gemini to transform or restructure the dataset using conversational English.")
                
                # Input command
                user_cmd = st.text_input("What changes would you like to make?", placeholder="e.g. 'extract first word of Customer Name' or 'split Notes into separate columns'...")
                
                if st.button("🤖 Generate Code", use_container_width=True, disabled=not user_cmd.strip()):
                    with st.spinner("Writing Pandas solution..."):
                        code_res = ai_helper.generate_pandas_cleaning_code(active_df, user_cmd, st.session_state["api_key"])
                        if code_res.get("success", False):
                            st.session_state["generated_code"] = code_res.get("code")
                            st.session_state["generated_explanation"] = code_res.get("explanation")
                            st.session_state["generated_instruction"] = user_cmd
                            if "code_error" in st.session_state:
                                del st.session_state["code_error"]
                        else:
                            st.error(code_res.get("error", "Failed to compile AI instructions."))
                
                # If code has been generated, show it with a confirmation button
                if "generated_code" in st.session_state:
                    st.markdown(f"**Suggested pandas commands for:** *\"{st.session_state['generated_instruction']}\"*")
                    st.code(st.session_state["generated_code"], language="python")
                    
                    st.markdown("### Explanation:")
                    st.markdown(st.session_state["generated_explanation"])
                    
                    if "code_error" in st.session_state:
                        st.error(f"Execution Error: {st.session_state['code_error']}")
                        
                    col_run1, col_run2 = st.columns(2)
                    with col_run1:
                        if st.button("🚀 Execute Code Suggestion", use_container_width=True, type="primary"):
                            try:
                                push_history()
                                parsed_df = ai_helper.execute_safe_pandas(active_df, st.session_state["generated_code"])
                                st.session_state["df"] = parsed_df
                                st.success("Executed successfully!")
                                # Remove generated code from session state on success to prevent repeated clicks
                                del st.session_state["generated_code"]
                                del st.session_state["generated_explanation"]
                                del st.session_state["generated_instruction"]
                                st.toast("AI data restructuring completed successfully!")
                                st.rerun()
                            except Exception as run_err:
                                st.session_state["code_error"] = str(run_err)
                                st.rerun()
                    with col_run2:
                        if st.button("❌ Dismiss Suggestion", use_container_width=True):
                            del st.session_state["generated_code"]
                            del st.session_state["generated_explanation"]
                            del st.session_state["generated_instruction"]
                            if "code_error" in st.session_state:
                                del st.session_state["code_error"]
                            st.rerun()

    # --------------------------------=========================
    # TAB 4: VISUAL DASHBOARD
    # --------------------------------=========================
    with tab_visual:
        st.markdown('<div class="section-header"><h4>🔍 Automated Statistical Distributions</h4></div>', unsafe_allow_html=True)
        col_v1, col_v2 = st.columns(2)
        
        with col_v1:
            st.plotly_chart(visualizer.make_correlation_heatmap(active_df), use_container_width=True)
            
        with col_v2:
            st.plotly_chart(visualizer.make_missing_values_heatmap(active_df), use_container_width=True)
            
        # Draw a bar chart of missing values as well if there are missing values
        missing_bar = visualizer.make_missing_values_bar(active_df)
        if missing_bar:
            st.plotly_chart(missing_bar, use_container_width=True)
            
        st.markdown('<div class="section-header"><h4>📊 Custom Interactive Plot Builder</h4></div>', unsafe_allow_html=True)
        st.markdown("Interactively plot columns using a fully customizable graphing utility.")
        
        col_b1, col_b2 = st.columns([1, 3])
        
        with col_b1:
            with st.container(border=True):
                ch_type = st.selectbox("Chart Type", options=["Scatter Plot", "Bar Chart", "Line Chart", "Area Chart", "Histogram", "Box Plot"])
                x_axis = st.selectbox("X-Axis Variable", options=active_df.columns)
                
                # Y-axis optional
                y_opts = ["None"] + list(active_df.columns)
                y_axis = st.selectbox("Y-Axis Variable (Optional)", options=y_opts, key="y_axis_select")
                y_val = None if y_axis == "None" else y_axis
                
                color_opts = ["None"] + list(active_df.columns)
                color_group = st.selectbox("Color / Grouping Variable", options=color_opts)
                color_val = None if color_group == "None" else color_group
                
                ch_title = st.text_input("Chart Title", placeholder="Type custom title...")
                
        with col_b2:
            # Build the custom chart
            fig_custom = visualizer.build_custom_chart(active_df, ch_type, x_axis, y_val, color_val, ch_title)
            st.plotly_chart(fig_custom, use_container_width=True)

    # --------------------------------=========================
    # TAB 5: EXPORT CENTER
    # --------------------------------=========================
    with tab_export:
        st.markdown('<div class="section-header"><h4>⚖️ Data Cleaning Summary Report</h4></div>', unsafe_allow_html=True)
        st.markdown("Review a side-by-side comparison of your dataset before and after the cleaning operations.")
        
        # Calculate stats
        orig_metrics = profiler.get_basic_metrics(st.session_state["raw_df"])
        clean_metrics = profiler.get_basic_metrics(active_df)
        
        rep_data = {
            "Metric": ["Row Count", "Column Count", "Duplicate Rows", "Total Null Cells", "Null Cell %", "Memory Size"],
            "Original Dataset": [
                f"{orig_metrics['rows']:,}",
                f"{orig_metrics['columns']:,}",
                f"{orig_metrics['duplicate_count']:,}",
                f"{orig_metrics['null_count']:,}",
                f"{orig_metrics['null_percentage']:.2f}%",
                orig_metrics['memory_usage']
            ],
            "Cleaned Dataset": [
                f"{clean_metrics['rows']:,}",
                f"{clean_metrics['columns']:,}",
                f"{clean_metrics['duplicate_count']:,}",
                f"{clean_metrics['null_count']:,}",
                f"{clean_metrics['null_percentage']:.2f}%",
                clean_metrics['memory_usage']
            ]
        }
        rep_df = pd.DataFrame(rep_data)
        st.dataframe(rep_df, use_container_width=True, hide_index=True)
        
        st.markdown('<div class="section-header"><h4>💾 Export Your Dataset</h4></div>', unsafe_allow_html=True)
        st.markdown("Download your restructured, clean, and complete dataset to your computer.")
        
        col_ex1, col_ex2 = st.columns(2)
        
        with col_ex1:
            # CSV Download
            csv_buffer = io.StringIO()
            active_df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue().encode('utf-8')
            
            st.download_button(
                label="📥 Download Cleaned CSV",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary"
            )
            st.markdown('<p style="font-size:0.8rem; color:#9ca3af; text-align:center;">Ideal for standard data analyses, database loading, and scripts.</p>', unsafe_allow_html=True)
            
        with col_ex2:
            # Excel Download
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                active_df.to_excel(writer, index=False, sheet_name="Cleaned Data")
            excel_data = excel_buffer.getvalue()
            
            st.download_button(
                label="📥 Download Cleaned Excel (.xlsx)",
                data=excel_data,
                file_name="cleaned_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
            st.markdown('<p style="font-size:0.8rem; color:#9ca3af; text-align:center;">Ideal for Microsoft Excel reporting, pivot tables, and client distributions.</p>', unsafe_allow_html=True)
