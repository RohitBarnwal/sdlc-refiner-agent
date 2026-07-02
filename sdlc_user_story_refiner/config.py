from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AgentConfig(BaseSettings):
    """
    Configuration for the User Story Refiner Agent.
    """

    default_llm: str = Field(default="gemini-2.5-pro", alias="DEFAULT_LLM")
    spanner_project_id: str | None = Field(
        default=None, alias="SPANNER_PROJECT_ID"
    )
    spanner_instance_id: str | None = Field(
        default=None, alias="SPANNER_INSTANCE_ID"
    )
    spanner_database_id: str | None = Field(
        default=None, alias="SPANNER_DATABASE_ID"
    )

    # Jira MCP Configuration
    jira_url: str | None = Field(default=None, alias="JIRA_URL")
    jira_api_token: str | None = Field(default=None, alias="JIRA_API_TOKEN")
    jira_user_email: str | None = Field(default=None, alias="JIRA_USER_EMAIL")

    # GitHub MCP Configuration
    github_personal_access_token: str | None = Field(
        default=None, alias="GITHUB_PERSONAL_ACCESS_TOKEN"
    )

    # Confluence MCP Configuration
    confluence_url: str | None = Field(default=None, alias="CONFLUENCE_URL")
    confluence_api_token: str | None = Field(
        default=None, alias="CONFLUENCE_API_TOKEN"
    )
    confluence_user_email: str | None = Field(
        default=None, alias="CONFLUENCE_USER_EMAIL"
    )

    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_ignore_empty=True,
        env_file=".env",
        env_file_encoding="utf-8",
        cli_parse_args=False,
        extra="ignore",
        populate_by_name=True,
    )


config = AgentConfig()
