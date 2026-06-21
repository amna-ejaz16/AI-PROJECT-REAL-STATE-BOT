# 🏢 AI Real Estate Investment Bot

A multi-agent AI system that researches retail property investment opportunities in **any city or country** and produces a structured, investor-ready report — complete with an opportunities table, a risk matrix, and a clear BUY/HOLD/AVOID recommendation per location.

Built with [CrewAI](https://github.com/crewAIInc/crewAI) for agent orchestration, [Groq](https://groq.com/) (Llama 3.3 70B) for fast LLM inference, and [Serper](https://serper.dev/) for live web search grounding.

## How it works

Two agents run sequentially in a CrewAI pipeline:

```
City input ──▶ Property Researcher ──▶ Investment Analyst ──▶ Final report
               (web search + LLM)        (synthesis only)
```

1. **Property Researcher** — searches the web (via Serper) for current market data on the target city, then writes a research note covering market overview, top investment zones, price/yield/cap-rate benchmarks, key risks, and an emerging opportunity.
2. **Investment Analyst** — takes that research note and produces the final report: an Executive Summary, a **Top 3 Opportunities** table, a **Risk Matrix** table, and a final Recommendation — using only the data gathered for that specific city.

Every run is dynamic: nothing about the report content is hardcoded or templated per city, it's generated fresh from the research note each time.

## Features

- 🌆 **Any city, on demand** — type any city or country name; no pre-built dataset.
- 🔎 **Live web search grounding** — the researcher uses Serper to pull current market data instead of relying purely on the model's training knowledge.
- 📊 **Structured output** — every report includes a markdown opportunities table and a 3-row risk matrix (Risk / Impact / Mitigation), not just prose.
- 🖥️ **Streamlit GUI** — enter a city, watch live progress, and view the rendered report (real headings, bold text, and tables) directly in the browser.
- 🗂️ **Session history** — every report generated in a session stays browsable in collapsible panels.
- 📝 **Plain-text export** — every run also saves `research_output.txt` and `final_investment_report.txt` to disk.
- 💻 **CLI mode** — run the same pipeline from the terminal via `crew.py`.
- ⚙️ **Quota-aware by design** — search tool calls are capped (`max_iter`, `parallel_tool_calls=False`) to avoid burning through Groq/Serper free-tier limits on a single run.

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | [CrewAI](https://pypi.org/project/crewai/) `1.14.7` |
| LLM | Groq — `llama-3.3-70b-versatile` (via `litellm`) |
| Web search tool | `crewai_tools.SerperDevTool` (Serper API) |
| GUI | Streamlit |
| Config | `python-dotenv` |

## Project structure

```
.
├── agents.py        # Agent definitions: property_researcher, property_analyst
├── tasks.py         # create_tasks(city) — builds the research + analysis tasks per city
├── crew.py          # run_investment_analysis(city) + CLI entry point
├── tools.py         # SerperDevTool instance (search_tool)
├── app.py           # Streamlit GUI
├── requirements.txt
├── .env             # GROQ_API_KEY, SERPER_API_KEY (not committed)
├── research_output.txt          # Latest researcher output (generated)
└── final_investment_report.txt  # Latest final report (generated)
```

## Prerequisites

- Python 3.13
- A [Groq API key](https://console.groq.com/keys) (required)
- A [Serper API key](https://serper.dev/) (optional — without it, the researcher falls back to the model's own knowledge instead of live web search)

## Setup

**1. Create and activate a virtual environment**

PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Command Prompt:
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure API keys**

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_key_here
SERPER_API_KEY=your_serper_key_here
```

## Usage

**Streamlit GUI:**
```bash
streamlit run app.py
```
Enter a city, click **Generate Investment Report**, and the rendered report appears in the page once the agents finish (typically 1–3 minutes, depending on Groq rate limits).

**CLI:**
```bash
python crew.py
```
Prompts for a city (defaults to Karachi if left blank), prints the report to the terminal, and saves `research_output.txt` / `final_investment_report.txt`.

## Configuration notes

- **Model**: both agents share one `crewai.LLM` instance pointed at `groq/llama-3.3-70b-versatile` (the `groq/` prefix is required for litellm routing).
- **Rate-limit safeguards**: `max_rpm=4` on both agents, `max_iter=1` on the researcher, and `parallel_tool_calls=False` on the shared LLM — Groq's models can issue several search calls in a single turn, so without this a single run could burn through several Serper queries at once.
- **`litellm.cache = None`** is set before any LLM calls — required to avoid a caching bug in this litellm version when used with CrewAI's `LLM` wrapper.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'litellm'` (or similar) | Your virtual environment isn't activated. Activate it (see Setup) before running `streamlit run app.py` or `python crew.py`. |
| Sidebar shows `❌ GROQ_API_KEY missing` | Add a `.env` file with `GROQ_API_KEY=...` in the project root. |
| `⚠️ SERPER_API_KEY missing (web search disabled)` | Optional — the app still works, but the researcher will rely on the model's own knowledge instead of live search. |
| Analysis fails or times out | You may have hit a Groq rate limit. Wait ~60 seconds and retry, or run `python crew.py` in a terminal to see the full traceback. |
"# AI Real Estate Bot" 
