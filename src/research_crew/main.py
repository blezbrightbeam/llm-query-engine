"""
Main entry point for the Research Crew
"""

import sys
from pathlib import Path

# Add parent directory to path for standalone execution
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from .crew import ResearchCrew
except ImportError:
    # Fallback for direct execution
    from research_crew.crew import ResearchCrew


def run_research(topic: str) -> str:

    crew = ResearchCrew()
    
    inputs = {
        "topic": topic
    }
    
    result = crew.kickoff(inputs)
    return result


if __name__ == "__main__":
    # Example usage
    topic = "artificial intelligence in healthcare"
    result = run_research(topic)
    print(f"Research results for '{topic}':")
    print(result)
