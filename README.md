# AetherClean AI - Smart Data Cleaning & Analytics Engine

AetherClean AI is an advanced, premium, interactive web-based data workspace designed to automate dataset profiling, structured value imputation, schema transformations, and dynamic charting. Integrated with **Google Gemini AI**, the application enables users to run professional quality audits and direct complex data transformations using simple conversational English.

The name **"Aether"** represents the ancient "Fifth Element"—a realm of absolute purity and light. This application embodies that concept by taking cluttered, raw, and noisy spreadsheets and purifying them into crystal-clear, analysis-ready repositories.

---

## Premium Design & Glassmorphism Aesthetic
AetherClean AI is designed to look and feel like an elite, high-end dashboard. By injecting custom CSS directly into Streamlit, it achieves:
* Glassmorphism Panels**: Translucent boundaries, glowing borders, and modern dark backgrounds.
* Modern Typography**: Tailored typography using Google Fonts (Outfit and Inter).
* Micro-Animations**: Elegant hover states, glowing metric cards, and responsive transition states.
* Dynamic Indicators**: Color-coded missing data KPIs (green for clean, amber for warnings, and red for highly incomplete states) that update instantly as you clean the data.

---

## Key Features

### 1.Comprehensive Data Profiler
* High-Level KPIs**: Instantly calculates and displays row counts, column counts, null cell percentages, duplicate counts, and RAM memory footprints.
* Interactive Schema Profile**: Breaks down every column by its Pandas type, automatically detected semantic class, null rates, and unique cardinality counts.
* First-100-Rows Explorer**: Click columns to sort or filter data live.

### 2.Smart Value Imputer & Explicit Caster
* Value Imputation Strategies**:
  * Mean / Median: Fills missing numbers using averages or middle values (median protects against outliers).
  * Mode: Fills blank cells with the most frequent value (ideal for text/categories).
  * Linear Interpolation: Dynamically fills numerical sequences. **Upgraded to be alphanumeric pattern-aware**—it can parse, interpolate, and reconstruct sequential patterns containing text prefixes/suffixes (e.g., transforming `["EMP-1001", None, "EMP-1003"]` to include `"EMP-1002"` without losing formatting).
  * Random Distribution Sampling: Fills nulls by sampling from existing entries, preserving standard deviation and data spreads.
  * Zero / Min / Max: Fast mathematical boundary fills.
  * Missing Placeholder: Fills blank categories with `"Missing"` or `"Unknown"`.
  * Forward Fill / Backward Fill: Propagates surrounding values forward or backward.
* Explicit Type Casting: Forces columns explicitly into *Float, Integer, String, Categorical, Boolean, or Datetime* types, cleanly handling formatting issues (like stripping `$` or `%`).
* Automated Pipelines: Trim whitespaces, drop duplicates, standardize date columns, and adjust header cases in a single click.

### 3.Conversational Gemini AI Assistant
* AI-Generated Quality Audit: Rates your dataset out of 100 with clear reasoning, compiling top critical formatting issues and business insights.
* Natural-Language Cleaning Commands: Instruct complex data changes (e.g., *"split Customer Name into first and last name"* or *"replace $ symbols and convert Amount to float"*). Gemini generates the exact Pandas Python code, explains its actions, and lets you execute it safely in an isolated local sandbox container in a single click.

### 4.Operations Undo History Stack
* Features a built-in state-tracking system allowing you to **Undo** any cleaning action step-by-step or **Reset** the dataset back to its original uploaded state in case you make a mistake.

### 5.Dynamic Graphing Dashboard
* Automated Heatmaps: Renders Plotly correlation matrices and missing value spatial distribution grids.
* Custom Plot Builder: Select *Scatter, Bar, Line, Area, Histogram, or Box Plot* types, configure X/Y variables, group by color using a grouping column, and add custom titles without writing a line of code.

### 6.Export Center
* Shows a side-by-side comparison of metrics (original vs. cleaned dataset).
* Supports downloading your purified datasets instantly as complete **CSV** or styled **Excel (.xlsx)** sheets.

---

## Technology Stack
* Python: Core programming language and business logic.
* Streamlit: Web application framework.
* Vanilla CSS: Custom styling, Outfit/Inter typography, and glassmorphic designs.
* Pandas: In-memory high-speed table (DataFrame) manipulation.
* NumPy: Linear algebra and random array sampling.
* Plotly: Interactive graphing pipeline.
* Google Gemini AI: Natural language processing, code generation, and quality auditing.

---

## Project Architecture
* `app.py`: Main layout coordinator managing tabs, state configurations, sidebar loaders, and sidebar API key setups.
* `requirements.txt`: Standardized python package dependency definitions.
* `utils/styles.py`: Glassmorphism and Outfit/Inter custom styling system.
* `utils/profiler.py`: Column profiling, cardinality counts, and high-level KPIs.
* `utils/cleaner.py`: Advanced Pandas data cleaning, automated pipelines, date parsers, type casting, and pattern-aware sequence interpolation.
* `utils/visualizer.py`: Plotly heatmap managers, missing data metrics, and custom multi-axis interactive graph builders.
* `utils/ai_helper.py`: Safe local namespaces executing AI sandboxed commands, and official Gemini Generative AI client integrations.

---

## Installation & Running Guide

### 1. Prerequisites
Ensure you have **Python 3.10 or higher** installed on your system.

### 2. Clone the Repository

```bash
git clone https://github.com/your-username/your-repository-name.git
cd your-repository-name
```

###  3. Setup the Virtual Environment
Create and activate a virtual environment in the project directory:

```bash
# Create the virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate it (macOS/Linux)
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Setup Gemini API Key
To use the AI features without pasting your key on every boot, create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 6. Run the Application
Start the Streamlit server:

```bash
streamlit run app.py
```

The application will open automatically in your browser at: **`http://localhost:8501`**!

---

## Mock Data Sandbox
Don't have a dataset ready to test? Just click **"🚀 Load Messy Sample Data"** in the sidebar to load a pre-made transactional file complete with messy whitespaces, unparsed dates, non-numeric money formats, duplicates, and missing IDs to test-drive all of AetherClean AI's features immediately!
