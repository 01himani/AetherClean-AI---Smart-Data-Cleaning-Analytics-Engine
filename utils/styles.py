import streamlit as st

def inject_custom_css():
    """
    Injects custom, premium CSS styling into the Streamlit app.
    Features:
    - Imports modern Google Fonts (Outfit & Inter)
    - Custom styled glassmorphic containers (.css-card)
    - Smooth hover micro-animations on interactive elements
    - Polished headers with subtle gradients
    - Custom sidebar header branding
    """
    css_code = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

    /* Font applications */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    /* Elegant gradient title */
    .premium-title {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        font-family: 'Outfit', sans-serif;
    }
    
    .premium-subtitle {
        color: #9ca3af;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 400;
    }

    /* Glassmorphic card layout */
    .css-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .css-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.3);
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.08);
        background: rgba(255, 255, 255, 0.05);
    }

    /* Beautiful metric card styles */
    .metric-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #f3f4f6;
        font-family: 'Outfit', sans-serif;
        margin-top: 0.25rem;
    }
    
    .metric-label {
        font-size: 0.85rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #9ca3af;
    }

    /* Pill-like badge tags */
    .badge {
        display: inline-block;
        padding: 0.25em 0.6em;
        font-size: 75%;
        font-weight: 700;
        line-height: 1;
        text-align: center;
        white-space: nowrap;
        vertical-align: baseline;
        border-radius: 10rem;
        margin-right: 0.35rem;
    }
    
    .badge-primary {
        background-color: rgba(99, 102, 241, 0.15);
        color: #818cf8;
        border: 1px solid rgba(99, 102, 241, 0.3);
    }
    
    .badge-secondary {
        background-color: rgba(168, 85, 247, 0.15);
        color: #c084fc;
        border: 1px solid rgba(168, 85, 247, 0.3);
    }
    
    .badge-warning {
        background-color: rgba(245, 158, 11, 0.15);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }

    /* Premium headers with glowing side border */
    .section-header {
        border-left: 4px solid #6366f1;
        padding-left: 0.75rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        font-weight: 700;
        color: #f3f4f6;
    }

    /* Light mode / Dark mode global standard overrides */
    div.stButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    div.stButton > button:hover {
        background-color: #6366f1 !important;
        color: white !important;
        border-color: #6366f1 !important;
        transform: scale(1.02);
    }
    
    /* Clean, custom styling for dataframe containers */
    .element-container iframe {
        border-radius: 12px;
    }
    </style>
    """
    st.markdown(css_code, unsafe_allow_html=True)
