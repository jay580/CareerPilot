from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from .nodes.advisor_agent import advisor_agent
from .nodes.cover_letter import cover_letter_agent
from .nodes.matcher_agent import matcher_agent
from .nodes.resume_parser import resume_parser
from .nodes.search_agent import search_agent
from .state import JobSearchState

MINIMUM_JOB_COUNT = 5
MAX_SEARCH_ATTEMPTS = 3


def _route_search(state: JobSearchState) -> str:
    if (
        len(state.get("raw_jobs", [])) < MINIMUM_JOB_COUNT
        and state.get("search_attempts", 0) < MAX_SEARCH_ATTEMPTS
    ):
        return "search_agent"
    return "matcher_agent"


def build_graph(checkpointer=None):
    """Build the workflow, pausing before on-demand cover letter generation."""
    checkpointer = checkpointer or MemorySaver()
    workflow = StateGraph(JobSearchState)
    workflow.add_node("resume_parser", resume_parser)
    workflow.add_node("search_agent", search_agent)
    workflow.add_node("matcher_agent", matcher_agent)
    workflow.add_node("advisor_agent", advisor_agent)
    workflow.add_node("cover_letter_agent", cover_letter_agent)

    workflow.add_edge(START, "resume_parser")
    workflow.add_edge("resume_parser", "search_agent")
    workflow.add_conditional_edges("search_agent", _route_search)
    workflow.add_edge("matcher_agent", "advisor_agent")
    workflow.add_edge("advisor_agent", "cover_letter_agent")
    workflow.add_edge("cover_letter_agent", END)
    return workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["cover_letter_agent"],
    )
