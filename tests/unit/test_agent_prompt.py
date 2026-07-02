from sdlc_user_story_refiner.config import AgentConfig
from sdlc_user_story_refiner.prompt import get_prompt


def test_get_prompt_with_spanner():
    """Test that the prompt includes Spanner instructions when Spanner is enabled."""
    prompt = get_prompt(
        spanner_enabled=True,
        jira_enabled=False,
        github_enabled=False,
        confluence_enabled=False,
    )
    assert "### Historical Context Retrieval (Spanner)" in prompt
    assert "Actively query Spanner to retrieve relevant context" in prompt
    assert "Context Limitations" not in prompt


def test_get_prompt_without_tools():
    """Test that the prompt includes limitations instructions when all tools are disabled."""
    prompt = get_prompt(
        spanner_enabled=False,
        jira_enabled=False,
        github_enabled=False,
        confluence_enabled=False,
    )
    assert "### Context Limitations" in prompt
    assert (
        "You do NOT have access to search tools or external databases" in prompt
    )
    assert "### Historical Context Retrieval (Spanner)" not in prompt
    assert "## Exporting User Stories" not in prompt


def test_get_prompt_with_export_capabilities():
    """Test that the prompt includes export instructions when export integrations are enabled."""
    prompt = get_prompt(
        spanner_enabled=False,
        jira_enabled=True,
        github_enabled=True,
        confluence_enabled=True,
    )
    assert "## Exporting User Stories" in prompt
    assert "- **Jira**" in prompt
    assert "- **GitHub**" in prompt
    assert "- **Confluence**" in prompt


from unittest.mock import patch
import os

def test_agent_config_defaults():
    """Test that the agent config has expected default values."""
    with patch.dict(os.environ, {}, clear=True):
        config = AgentConfig(_env_file=None)
        assert config.default_llm == "gemini-2.5-pro"
        assert config.spanner_project_id is None
        assert config.jira_url is None
