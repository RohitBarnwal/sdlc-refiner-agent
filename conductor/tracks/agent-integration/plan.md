# Plan: Agent Integration of MCP Tools

## Objective
Integrate Jira and GitHub MCP toolsets into the `sdlc_user_story_refiner_agent` and update its instructions.

## Steps
1. **Tool Registration**:
   - Modify `sdlc_user_story_refiner/agent.py` to instantiate `McpToolset` for Jira and GitHub.
   - Add these toolsets to the `root_agent`.
2. **Prompt Engineering**:
   - Update `sdlc_user_story_refiner/prompt.py` to include instructions on when and how to export user stories to Jira/GitHub.
   - Add guidance on choosing the right platform based on user input.
3. **Testing**:
   - Run the agent locally and verify it can "see" the new tools.
   - Simulate a user story refinement followed by an export command.
