"""
Real Estate Investment Bot — Streamlit GUI
Run with: streamlit run app.py
"""

import os
import re
import time
import threading
import queue
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def render_report(report: str) -> None:
    """Render the analyst's markdown report with Streamlit's native renderer
    (real headings, bold text, and tables) instead of dumping raw text.
    The analyst inconsistently uses **Bold** or # ATX style for section
    headers, so standalone bold-only lines are normalized to a heading."""
    lines = []
    for line in report.splitlines():
        stripped = line.strip()
        if re.fullmatch(r"\*\*[^*]{1,78}\*\*", stripped):
            lines.append(f"### {stripped.strip('*')}")
        else:
            lines.append(line)
    st.markdown("\n".join(lines))


st.set_page_config(
    page_title="AI Real Estate Investment Bot",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown("""
<style>
    /* Main header */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    .main-header h1 { font-size: 2.4rem; margin: 0; font-weight: 700; }
    .main-header p  { font-size: 1rem; opacity: 0.85; margin-top: 0.5rem; }

    /* Report content: headings tight to their content, real tables */
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3 {
        margin-top: 0.6rem;
        margin-bottom: 0.4rem;
    }
    [data-testid="stMarkdownContainer"] p {
        margin-bottom: 0.6rem;
        line-height: 1.6;
    }
    [data-testid="stMarkdownContainer"] table {
        width: 100%;
        border-collapse: collapse;
        margin: 0.5rem 0 1.25rem 0;
    }
    [data-testid="stMarkdownContainer"] th {
        background: #0f3460;
        color: white;
        padding: 8px 12px;
        text-align: left;
    }
    [data-testid="stMarkdownContainer"] td {
        padding: 8px 12px;
        border-bottom: 1px solid #e2e8f0;
        word-break: break-word;
    }
    [data-testid="stMarkdownContainer"] tr:nth-child(even) td {
        background: #f8fafc;
    }

    /* Status badges */
    .badge-running  { background: #fef3c7; color: #92400e; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
    .badge-done     { background: #d1fae5; color: #065f46; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
    .badge-error    { background: #fee2e2; color: #991b1b; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.07);
    }

    /* Sidebar */
    .sidebar-info {
        background: #f0f4ff;
        border-radius: 8px;
        padding: 1rem;
        font-size: 0.85rem;
        color: #334155;
        margin-top: 1rem;
    }

    /* Responsive "Generate Investment Report" button */
    [data-testid="stBaseButton-primary"] {
        width: 100%;
        min-height: 44px;
        font-size: clamp(0.85rem, 2.2vw, 1.05rem);
        font-weight: 600;
        white-space: normal;
        word-break: break-word;
        line-height: 1.3;
        padding: 0.6rem 1rem;
        border-radius: 8px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    [data-testid="stBaseButton-primary"]:hover:not(:disabled) {
        transform: translateY(-1px);
        box-shadow: 0 4px 10px rgba(15, 52, 96, 0.25);
    }
    [data-testid="stBaseButton-primary"]:focus-visible {
        outline: 3px solid #0f3460;
        outline-offset: 2px;
    }
    @media (max-width: 640px) {
        [data-testid="stBaseButton-primary"] {
            min-height: 48px;
            font-size: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="main-header">
    <h1>🏢 AI Real Estate Investment Bot</h1>
    <p>Powered by CrewAI + Groq LLaMA 3.3 · Multi-Agent Intelligence · Professional Investment Reports</p>
</div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### ⚙️ Configuration")

   
    groq_key = os.getenv("GROQ_API_KEY", "")
    serper_key = os.getenv("SERPER_API_KEY", "")

    if groq_key:
        st.success("✅ GROQ API Key loaded")
    else:
        st.error("❌ GROQ_API_KEY missing in .env")

    if serper_key:
        st.success("✅ SERPER API Key loaded")
    else:
        st.warning("⚠️ SERPER_API_KEY missing (web search disabled)")

    st.markdown("---")
    st.markdown("### 🤖 Active Agents")
    st.markdown("1. **Property Researcher** — Searches web for live market data")
    st.markdown("2. **Investment Analyst** — Builds professional report from research")

    st.markdown("""
    <div class="sidebar-info">
    💡 <strong>Tip:</strong> Analysis takes 2–5 minutes depending on Groq rate limits.
    The agents will show live progress in the main area.
    </div>
    """, unsafe_allow_html=True)



col1, col2 = st.columns([2, 1])

with col1:
    city_input = st.text_input(
        "🌆 Enter City for Investment Analysis",
        value="Karachi",
        placeholder="e.g. Karachi, Lahore, Dubai, Istanbul...",
        help="Enter any city name. The AI agents will research current market data for this city.",
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    run_button = st.button(
        "🚀 Generate Investment Report",
        type="primary",
        use_container_width=True,
        disabled=not groq_key,
    )

st.markdown("---")


# ── Session State Init ─────────────────────────────────────────────────────────
if "report_history" not in st.session_state:
    st.session_state.report_history = []
if "is_running" not in st.session_state:
    st.session_state.is_running = False


# ── Run Analysis ───────────────────────────────────────────────────────────────
def run_crew_analysis(city: str, result_queue: queue.Queue):
    """Runs in a background thread; puts result or exception into queue."""
    try:
       
        from crew import run_investment_analysis
        result = run_investment_analysis(city)
        result_queue.put(("success", result))
    except Exception as e:
        result_queue.put(("error", str(e)))


if run_button and city_input.strip():
    city = city_input.strip()
    st.session_state.is_running = True

  
    status_placeholder = st.empty()
    progress_bar = st.progress(0)
    log_placeholder = st.empty()

    status_placeholder.markdown(
        f'<span class="badge-running">🔄 Running analysis for {city}...</span>',
        unsafe_allow_html=True,
    )

    # Agent progress steps (approximate)
    steps = [
        (10, "Agent 1 (Researcher) starting..."),
        (25, "Searching web for market data in " + city + "..."),
        (45, "Analyzing locations, demographics, and financial benchmarks..."),
        (60, "Agent 1 completing research report..."),
        (70, "Agent 2 (Analyst) starting..."),
        (85, "Building investment report and financial models..."),
        (95, "Finalizing recommendations and risk matrix..."),
    ]

    result_queue: queue.Queue = queue.Queue()
    thread = threading.Thread(
        target=run_crew_analysis,
        args=(city, result_queue),
        daemon=True,
    )
    thread.start()

    
    step_idx = 0
    while thread.is_alive():
        if step_idx < len(steps):
            pct, msg = steps[step_idx]
            progress_bar.progress(pct)
            log_placeholder.info(f"⏳ {msg}")
            step_idx += 1
        time.sleep(15)  

    thread.join()
    progress_bar.progress(100)

    
    status, payload = result_queue.get()

    if status == "success":
        report = payload
        status_placeholder.markdown(
            f'<span class="badge-done">✅ Analysis complete for {city}</span>',
            unsafe_allow_html=True,
        )
        log_placeholder.empty()

        # Save to history
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.session_state.report_history.append({
            "city": city,
            "timestamp": timestamp,
            "report": report,
        })

        # Metrics row
        st.markdown("### 📊 Report Generated")
        m1, m2, m3 = st.columns(3)
        m1.metric("City Analyzed", city)
        m2.metric("Agents Used", "2")
        m3.metric("Generated At", timestamp)

        # Report display
        st.markdown("### 📄 Investment Report")
        with st.container(border=True):
            render_report(report)

    else:
        status_placeholder.markdown(
            '<span class="badge-error">❌ Analysis failed</span>',
            unsafe_allow_html=True,
        )
        log_placeholder.empty()
        st.error(f"**Error:** {payload}")
        st.info(
            "Common fixes:\n"
            "- Check your GROQ_API_KEY in .env\n"
            "- Check your SERPER_API_KEY in .env\n"
            "- You may have hit Groq rate limits — wait 60 seconds and retry\n"
            "- Run `python crew.py` in terminal to see full traceback"
        )

    st.session_state.is_running = False


elif run_button and not city_input.strip():
    st.warning("Please enter a city name before running.")


# ── Report History ─────────────────────────────────────────────────────────────
if st.session_state.report_history:
    st.markdown("---")
    st.markdown("### 🗂️ Previous Reports (This Session)")

    for i, entry in enumerate(reversed(st.session_state.report_history)):
        with st.expander(f"📍 {entry['city']} — {entry['timestamp']}"):
            render_report(entry["report"])



if not run_button and not st.session_state.report_history:
    st.markdown("""
    <div style="text-align:center; padding: 3rem; color: #94a3b8;">
        <h3>👆 Enter a city and click "Generate Investment Report"</h3>
        <p>The AI agents will research the retail property market, analyze investment opportunities,<br>
        and deliver a professional report — all automatically.</p>
    </div>
    """, unsafe_allow_html=True)
