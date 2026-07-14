"""Application service for the LangGraph outline workflow."""

from ..agents.outline.graph import run_outline_graph


def generate_outline(payload: dict, *, force_fake: bool = False) -> dict:
    return run_outline_graph(payload, force_fake=force_fake)

