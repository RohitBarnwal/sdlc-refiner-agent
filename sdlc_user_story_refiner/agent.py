import logging

from google.adk.agents import LlmAgent
from google.adk.planners import BuiltInPlanner
from google.genai import types
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from .config import config
from .prompt import get_prompt
from .tools.spanner_query_tools import SpannerQueryTools
from .tools.artifact_tools import save_artifact

logger = logging.getLogger(__name__)

tools = []

# Spanner Tools
spanner_enabled = bool(
    config.spanner_project_id
    and config.spanner_instance_id
    and config.spanner_database_id
)
if spanner_enabled:
    logger.info("Enabling Spanner query tools.")
    tools.extend(SpannerQueryTools.get_toolset())

# Atlassian MCP Tools (Jira and Confluence)
jira_enabled = bool(
    config.jira_url and config.jira_api_token and config.jira_user_email
)
confluence_enabled = bool(
    config.confluence_url
    and config.confluence_api_token
    and config.confluence_user_email
)

if jira_enabled or confluence_enabled:
    logger.info("Enabling Atlassian MCP tools.")
    # Use Jira config as primary, fallback to Confluence
    url = config.jira_url or config.confluence_url
    email = config.jira_user_email or config.confluence_user_email
    token = config.jira_api_token or config.confluence_api_token
    
    atlassian_mcp = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",
                args=["-y", "@xuandev/atlassian-mcp"],
                env={
                    "ATLASSIAN_DOMAIN": url.replace("https://", "").replace("http://", "").split("/")[0],
                    "ATLASSIAN_EMAIL": email,
                    "ATLASSIAN_API_TOKEN": token,
                },
            )
        )
    )
    tools.append(atlassian_mcp)

# GitHub MCP Tools
github_enabled = bool(config.github_personal_access_token)
if github_enabled:
    logger.info("Enabling GitHub MCP tools.")
    github_mcp = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",
                args=["-y", "@modelcontextprotocol/server-github"],
                env={
                    "GITHUB_PERSONAL_ACCESS_TOKEN": config.github_personal_access_token,
                },
            )
        )
    )
    tools.append(github_mcp)

# Save Artifact Tool (Persistent Story Archiving)
tools.append(save_artifact)

instruction_text = get_prompt(
    spanner_enabled=spanner_enabled,
    jira_enabled=jira_enabled,
    github_enabled=github_enabled,
    confluence_enabled=confluence_enabled,
)


root_agent = LlmAgent(
    name="sdlc_user_story_refiner_agent",
    model=config.default_llm,
    description="Agent to help create and refine user stories based on input requirements or draft user stories.",
    instruction=instruction_text,
    planner=BuiltInPlanner(
        thinking_config=types.ThinkingConfig(
            include_thoughts=True,
            thinking_budget=-1,
        )
    ),
    tools=tools,
)

from google.adk.apps import App

app = App(root_agent=root_agent, name="sdlc_user_story_refiner")
