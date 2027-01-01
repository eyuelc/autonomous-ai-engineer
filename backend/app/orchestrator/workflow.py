
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.agents.requirements_agent import analyze_requirements
from app.agents.architecture_agent import design_architecture


class WorkflowState(TypedDict):
    project_description: str
    requirements: dict
    architecture: dict


def requirements_node(state: WorkflowState):
    result = analyze_requirements(state["project_description"])

    return {
        "requirements": result.model_dump()
    }


def architecture_node(state: WorkflowState):
    result = design_architecture(state["requirements"])

    return {
        "architecture": result.model_dump()
    }


def build_workflow():

    graph = StateGraph(WorkflowState)

    graph.add_node("requirements_agent", requirements_node)
    graph.add_node("architecture_agent", architecture_node)

    graph.add_edge(START, "requirements_agent")
    graph.add_edge("requirements_agent", "architecture_agent")
    graph.add_edge("architecture_agent", END)

    return graph.compile()


workflow = build_workflow()
