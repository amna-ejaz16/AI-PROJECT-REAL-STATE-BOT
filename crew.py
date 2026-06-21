import os
import litellm
from dotenv import load_dotenv
from crewai import Crew, Process
from agents import property_researcher, property_analyst
from tasks import create_tasks

load_dotenv()


litellm.cache = None


def run_investment_analysis(city: str = "Karachi") -> str:
    """
    Run the full 2-agent investment analysis pipeline for a given city.
    Returns the final report as a string.
    """
    print(f"\n{'='*60}")
    print(f"  Starting Real Estate Investment Analysis for: {city}")
    print(f"{'='*60}\n")

    # Create fresh tasks for this city
    research_task, analysis_task = create_tasks(city)

    crew = Crew(
        agents=[property_researcher, property_analyst],
        tasks=[research_task, analysis_task],
        process=Process.sequential,   # Researcher runs first, then analyst
        verbose=True,
    )

    # Pass city as a dynamic input variable (used in agent goals via {city})
    result = crew.kickoff(inputs={"city": city})

    # crew.kickoff() returns a CrewOutput object; convert to string for display
    return str(result)


# ── Entry point for running from terminal ─────────────────────────────────────
if __name__ == "__main__":
    city = input("Enter the city to analyze (default: Karachi): ").strip()
    if not city:
        city = "Karachi"

    report = run_investment_analysis(city)

    print("\n" + "="*60)
    print("  FINAL INVESTMENT REPORT")
    print("="*60)
    print(report)
    print("\nReport also saved to: final_investment_report.txt")
