from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from langchain_community.tools import DuckDuckGoSearchRun

# Initialize the search tool
search_tool = DuckDuckGoSearchRun()

@CrewBase
class WellnessBlogCrew():
    """WellnessBlog crew"""
    
    # We define the locations of the yaml config files explicitly
    # if using the @CrewBase decorator from crewai.project
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def profile_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['profile_analyst'],
            verbose=True
        )

    @agent
    def wellness_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['wellness_researcher'],
            # Giving the researcher the ability to search the web
            tools=[search_tool],
            verbose=True
        )

    @agent
    def content_strategist(self) -> Agent:
        return Agent(
            config=self.agents_config['content_strategist'],
            verbose=True
        )

    @agent
    def empathy_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['empathy_writer'],
            verbose=True
        )

    @agent
    def quality_editor(self) -> Agent:
        return Agent(
            config=self.agents_config['quality_editor'],
            verbose=True
        )

    @task
    def analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['analysis_task'],
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'],
        )

    @task
    def outlining_task(self) -> Task:
        return Task(
            config=self.tasks_config['outlining_task'],
        )

    @task
    def drafting_task(self) -> Task:
        return Task(
            config=self.tasks_config['drafting_task'],
        )

    @task
    def editing_task(self) -> Task:
        return Task(
            config=self.tasks_config['editing_task'],
            output_file='final_blog_post.md' # Saves the output explicitly
        )

    @crew
    def crew(self) -> Crew:
        """Creates the WellnessBlog crew"""
        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # memory=True, # Note: Setting this to True usually requires an embedder configuration. Let's keep it default.
        )
