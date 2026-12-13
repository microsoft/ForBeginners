"""Resolve versioned Foundry agents without falling back to classic agents."""

import os


async def get_agent_version(project):
    reference = os.getenv("AZURE_EXISTING_AGENT_ID") or os.getenv("AZURE_AI_AGENT_ID")
    if reference:
        if reference.startswith("asst_") or ":" not in reference:
            raise ValueError(
                "AZURE_EXISTING_AGENT_ID must be a current Foundry name:version, "
                "not a classic assistant ID. Clear it to use AZURE_AI_AGENT_NAME."
            )
        name, version = reference.rsplit(":", 1)
        return await project.agents.get_version(agent_name=name, agent_version=version)
    agent = await project.agents.get(agent_name=os.environ["AZURE_AI_AGENT_NAME"])
    return agent.versions.latest


def agent_reference(agent):
    return {"name": agent.name, "version": agent.version, "type": "agent_reference"}


def agent_details(agent):
    """Keep the existing /agent and frontend settings response shape."""
    details = agent.as_dict()
    details.update(agent.definition.as_dict())
    return details
