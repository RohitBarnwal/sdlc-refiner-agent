import importlib
import sys
import pytest
from unittest.mock import patch, MagicMock

# Import the config class so we can patch its values
from sdlc_user_story_refiner.config import AgentConfig


def test_agent_tool_loading_all_disabled():
    """Test that no external tools are registered when configurations are missing."""
    import sdlc_user_story_refiner.config
    
    # Force all config values to None/empty
    config = sdlc_user_story_refiner.config.config
    config.spanner_project_id = None
    config.spanner_instance_id = None
    config.spanner_database_id = None
    config.jira_url = None
    config.jira_api_token = None
    config.jira_user_email = None
    config.github_personal_access_token = None
    config.confluence_url = None
    config.confluence_api_token = None
    config.confluence_user_email = None

    # Reload agent module with the updated config
    import sdlc_user_story_refiner.agent
    importlib.reload(sdlc_user_story_refiner.agent)
    
    # Assert tools is empty (or only has save_artifact if that's registered)
    # Since save_artifact is registered globally, tools list has at least save_artifact
    assert not sdlc_user_story_refiner.agent.spanner_enabled
    assert not sdlc_user_story_refiner.agent.jira_enabled
    assert not sdlc_user_story_refiner.agent.github_enabled
    assert not sdlc_user_story_refiner.agent.confluence_enabled


def test_agent_tool_loading_all_enabled():
    """Test that all toolsets are correctly populated when configurations are provided."""
    import sdlc_user_story_refiner.config
    
    # Set mock configuration properties directly
    config = sdlc_user_story_refiner.config.config
    config.spanner_project_id = "test-project"
    config.spanner_instance_id = "test-instance"
    config.spanner_database_id = "test-db"
    config.jira_url = "https://test-jira.atlassian.net"
    config.jira_api_token = "jira-token"
    config.jira_user_email = "jira-user@example.com"
    config.github_personal_access_token = "github-token"
    config.confluence_url = "https://test-confluence.atlassian.net"
    config.confluence_api_token = "confluence-token"
    config.confluence_user_email = "confluence-user@example.com"

    # Mock SpannerQueryTools to avoid authenticating with Google Cloud during unit test
    with patch("sdlc_user_story_refiner.tools.spanner_query_tools.SpannerQueryTools.get_toolset") as mock_spanner:
        mock_spanner.return_value = [MagicMock(name="SpannerToolset")]
        
        # Reload agent
        import sdlc_user_story_refiner.agent
        importlib.reload(sdlc_user_story_refiner.agent)
        
        assert sdlc_user_story_refiner.agent.spanner_enabled
        assert sdlc_user_story_refiner.agent.jira_enabled
        assert sdlc_user_story_refiner.agent.github_enabled
        assert sdlc_user_story_refiner.agent.confluence_enabled
        
        # Clean up by reloading config back to environment defaults
        importlib.reload(sdlc_user_story_refiner.config)
        importlib.reload(sdlc_user_story_refiner.agent)
