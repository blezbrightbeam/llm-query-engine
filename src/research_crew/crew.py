import os
from pathlib import Path
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

from .tools import get_research_tools, get_analysis_tools


@CrewBase
class ResearchCrew:
    
    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def researcher(self) -> Agent:
        """Create the researcher agent"""
        return Agent(
            config=self.agents_config['researcher'],
            verbose=True,
            tools=get_research_tools()
        )

    @agent
    def analyst(self) -> Agent:
        """Create the analyst agent"""
        return Agent(
            config=self.agents_config['analyst'], 
            verbose=True,
            tools=get_analysis_tools()
        )

    @task
    def research_task(self) -> Task:
        """Create the research task"""
        return Task(
            config=self.tasks_config['research_task'],
            agent=self.researcher()
        )

    @task
    def analysis_task(self) -> Task:
        """Create the analysis task"""
        return Task(
            config=self.tasks_config['analysis_task'],
            agent=self.analyst(),
            context=[self.research_task()]
        )

    @crew
    def crew(self) -> Crew:
        """Create and return the research crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )

    def kickoff(self, inputs: dict) -> str:
        """Execute the crew with given inputs"""
        return self.crew().kickoff(inputs=inputs)
