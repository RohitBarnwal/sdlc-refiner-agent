# Plan: MCP Setup for Jira and GitHub

## Objective
Configure the environment and agent configuration to support Jira and GitHub MCP servers.

## Steps
1. **Environment Configuration**:
   - Update `.env.example` with Jira/GitHub fields.
   - Update local `.env` (if exists) or prompt user for values.
2. **Code Configuration**:
   - Update `sdlc_user_story_refiner/config.py` to include Jira and GitHub settings.
3. **Verification**:
   - Ensure `uv sync` is up to date.
   - Test connectivity (if possible) or verify config loading.
