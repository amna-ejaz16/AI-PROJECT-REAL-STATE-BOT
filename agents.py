import os
import litellm
from dotenv import load_dotenv
from crewai import LLM, Agent
from tools import search_tool

load_dotenv()


litellm.cache = None
litellm.drop_params = True
import crewai.llms.cache as _crewai_cache
_crewai_cache.mark_cache_breakpoint = lambda msg: msg


import sys
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    temperature=0.7,
    max_tokens=900,
    parallel_tool_calls=False,
)


property_researcher = Agent(
    llm=llm,
    role="Retail Property Investment Researcher",
    goal="Analyze retail property investment opportunities in {city} covering market trends, top locations, yields, and risks.",
    backstory="Commercial real estate expert with 10 years analyzing retail markets across South Asia and the Middle East.",
    tools=[search_tool],
    allow_delegation=False,
    verbose=False,
    max_iter=1,
    max_rpm=4,
)


property_analyst = Agent(
    llm=llm,
    role="Real Estate Investment Analyst",
    goal="Write a concise, professional investment report from the research with clear BUY/HOLD/AVOID recommendations.",
    backstory="Senior analyst specializing in investor-grade property reports for emerging markets.",
    tools=[],
    allow_delegation=False,
    verbose=False,
    max_iter=2,
    max_rpm=4,
)
