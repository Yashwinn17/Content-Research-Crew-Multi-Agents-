"""
Day 15: Content Research Crew
4 agents: Researcher -> Writer -> Editor -> SEO Optimizer
Process: Sequential
"""

import os

from dotenv import load_dotenv

from crewai import Agent, Crew, Process, Task
from crewai_tools import TavilySearchTool

from src.llm_provider import LLMProviderFactory
from src.models import ArticleTopic
from src.prompts import (
    EDITOR_BACKSTORY,
    EDITOR_GOAL,
    EDITOR_ROLE,
    EDITOR_TASK,
    RESEARCHER_BACKSTORY,
    RESEARCHER_GOAL,
    RESEARCHER_ROLE,
    RESEARCHER_TASK,
    SEO_OPTIMIZER_BACKSTORY,
    SEO_OPTIMIZER_GOAL,
    SEO_OPTIMIZER_ROLE,
    SEO_OPTIMIZER_TASK,
    WRITER_BACKSTORY,
    WRITER_GOAL,
    WRITER_ROLE,
    WRITER_TASK,
)
from src.tools import keyword_density_checker, seo_title_optimizer, word_counter

load_dotenv()


class ContentResearchCrew:
    """Build and run the 4-agent sequential content pipeline."""

    def __init__(self, llm_provider: str = "gemini", verbose: bool = True):
        self.verbose = verbose
        self.llm_provider = llm_provider.lower()
        self._setup_tools()
        self._setup_llms()
        self._build_agents()

    def _setup_tools(self):
        """Initialize tools. Tavily requires an API key."""
        try:
            self.search_tool = TavilySearchTool(
                api_key=os.getenv("TAVILY_API_KEY"),
                max_results=5,
            )
            print("Tavily search tool initialized")
        except Exception as exc:
            print(f"Tavily tool failed: {exc}")
            print("Research agent will work without web search.")
            self.search_tool = None

    def _setup_llms(self):
        """Initialize all agent LLMs from the selected provider."""
        if self.llm_provider not in {"gemini", "ollama"}:
            raise ValueError("llm_provider must be 'gemini' or 'ollama'")

        if self.llm_provider == "gemini":
            llm_getter = LLMProviderFactory.get_gemini
            llm_kwargs = {}
            provider_label = f"Gemini {LLMProviderFactory.GEMINI_MODEL}"
        else:
            llm_getter = LLMProviderFactory.get_ollama
            llm_kwargs = {"model": "qwen2.5:7b"}
            provider_label = "Ollama qwen2.5:7b"

        self.research_llm = llm_getter(temperature=0.2, **llm_kwargs)
        self.writer_llm = llm_getter(temperature=0.5, **llm_kwargs)
        self.editor_llm = llm_getter(temperature=0.1, **llm_kwargs)
        self.seo_llm = llm_getter(temperature=0.2, **llm_kwargs)

        print(f"Using {provider_label} for all agents")

    def _build_agents(self):
        """Create the 4 agents with roles, goals, tools, and selected LLMs."""
        researcher_tools = [word_counter]
        if self.search_tool:
            researcher_tools.insert(0, self.search_tool)

        self.researcher = Agent(
            role=RESEARCHER_ROLE,
            goal=RESEARCHER_GOAL,
            backstory=RESEARCHER_BACKSTORY,
            tools=researcher_tools,
            llm=self.research_llm,
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=5,
            memory=False,
        )

        self.writer = Agent(
            role=WRITER_ROLE,
            goal=WRITER_GOAL,
            backstory=WRITER_BACKSTORY,
            tools=[word_counter],
            llm=self.writer_llm,
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=3,
            memory=False,
        )

        self.editor = Agent(
            role=EDITOR_ROLE,
            goal=EDITOR_GOAL,
            backstory=EDITOR_BACKSTORY,
            tools=[word_counter],
            llm=self.editor_llm,
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=3,
            memory=False,
        )

        self.seo_optimizer = Agent(
            role=SEO_OPTIMIZER_ROLE,
            goal=SEO_OPTIMIZER_GOAL,
            backstory=SEO_OPTIMIZER_BACKSTORY,
            tools=[word_counter, keyword_density_checker, seo_title_optimizer],
            llm=self.seo_llm,
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=4,
            memory=False,
        )

    def build_tasks(self, topic_config: ArticleTopic) -> list[Task]:
        """Build the 4 sequential tasks."""
        focus_keywords_str = (
            ", ".join(topic_config.focus_keywords)
            if topic_config.focus_keywords
            else "identify the best keywords yourself"
        )

        research_task = Task(
            description=RESEARCHER_TASK.format(
                topic=topic_config.topic,
                target_audience=topic_config.target_audience,
            ),
            agent=self.researcher,
            expected_output=(
                "Comprehensive research with key findings, statistics, sources, "
                "and a detailed research summary about the topic."
            ),
        )

        write_task = Task(
            description=WRITER_TASK.format(
                topic=topic_config.topic,
                target_audience=topic_config.target_audience,
                article_length=topic_config.article_length,
            ),
            agent=self.writer,
            context=[research_task],
            expected_output=(
                "A complete, well-structured article with a compelling title, "
                "strong hook, clear sections, and a powerful conclusion."
            ),
        )

        edit_task = Task(
            description=EDITOR_TASK,
            agent=self.editor,
            context=[write_task, research_task],
            expected_output=(
                "Polished, publication-ready article with list of improvements "
                "and readability assessment."
            ),
        )

        seo_task = Task(
            description=SEO_OPTIMIZER_TASK.format(
                topic=topic_config.topic,
                focus_keywords=focus_keywords_str,
            ),
            agent=self.seo_optimizer,
            context=[edit_task],
            expected_output=(
                "Fully SEO-optimized article with primary keyword, meta description, "
                "SEO score, recommendations, and final optimized content."
            ),
        )

        return [research_task, write_task, edit_task, seo_task]

    def run(self, topic_config: ArticleTopic) -> dict:
        """Execute the full crew and return final and intermediate outputs."""
        print(f"\n{'=' * 60}")
        print("Launching Content Research Crew")
        print(f"Topic: {topic_config.topic}")
        print(f"Audience: {topic_config.target_audience}")
        print(f"Length: {topic_config.article_length}")
        print(f"{'=' * 60}\n")

        tasks = self.build_tasks(topic_config)

        crew = Crew(
            agents=[self.researcher, self.writer, self.editor, self.seo_optimizer],
            tasks=tasks,
            process=Process.sequential,
            verbose=self.verbose,
            memory=False,
        )

        result = crew.kickoff()

        task_outputs = []
        for task in tasks:
            if hasattr(task, "output") and task.output:
                task_outputs.append(
                    {
                        "agent": task.agent.role,
                        "output": str(task.output),
                    }
                )

        return {
            "final_output": str(result),
            "task_outputs": task_outputs,
            "topic": topic_config.topic,
            "usage_metrics": result.token_usage if hasattr(result, "token_usage") else {},
        }


if __name__ == "__main__":
    crew = ContentResearchCrew(llm_provider="gemini", verbose=True)

    topic = ArticleTopic(
        topic="How autonomous vehicles are changing urban mobility in 2025",
        target_audience="tech-savvy urban professionals",
        article_length="medium",
        focus_keywords=["autonomous vehicles", "self-driving cars", "urban mobility"],
    )

    result = crew.run(topic)
    print("\n" + "=" * 60)
    print("CREW COMPLETED")
    print("=" * 60)
    print(result["final_output"])
