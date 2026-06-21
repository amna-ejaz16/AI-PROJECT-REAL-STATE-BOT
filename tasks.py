from crewai import Task
from agents import property_researcher, property_analyst


def create_tasks(city: str):

    research_task = Task(
        description=(
            f"Write a retail property investment research note for {city}.\n"
            "Include: (1) market overview with key economic indicators, "
            "(2) top 3 investment zones with avg rent/sqft and vacancy rate, "
            "(3) typical price range, rental yield %, and cap rate, "
            "(4) top 3 risks, (5) one emerging opportunity. "
            "Use the search tool to find current market data where possible; "
            "fall back to realistic estimates based on your knowledge otherwise. Be concise."
        ),
        expected_output=(
            "A structured research note under 500 words covering all 5 points "
            "with specific figures and area names."
        ),
        agent=property_researcher,
        output_file="research_output.txt",
    )

    analysis_task = Task(
        description=(
            f"Using the research note, produce a structured investment report for {city} "
            "with these sections, in order:\n"
            "(1) Executive Summary.\n"
            "(2) Top 3 Opportunities — as a markdown table with columns "
            "Location | Score | Avg Rent/sqft | Vacancy Rate.\n"
            "(3) Risk Matrix — as a markdown table with columns Risk | Impact | Mitigation (3 rows).\n"
            "(4) Recommendation — BUY/HOLD/AVOID per location, with a one-line reason each.\n"
            "Format every table as a markdown table: a header row, then a "
            "|---|---|...| separator row, then the data rows.\n"
            f"Base every figure strictly on the research note for {city} — "
            "never reuse or invent data from a different city. "
            "Keep it under 650 words. Be direct and investor-ready."
        ),
        expected_output=(
            f"A professional investment report for {city} under 650 words with all 4 sections, "
            "two properly formatted markdown tables (opportunities and risk matrix), "
            "and a clear final recommendation per location."
        ),
        agent=property_analyst,
        output_file="final_investment_report.txt",
        context=[research_task],
    )

    return research_task, analysis_task
