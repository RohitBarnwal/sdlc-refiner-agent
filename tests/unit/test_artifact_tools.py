import pytest
from unittest.mock import AsyncMock, MagicMock
from google.adk.tools import ToolContext
from sdlc_user_story_refiner.tools.artifact_tools import save_artifact


@pytest.mark.asyncio
async def test_save_artifact_missing_params():
    """Test save_artifact returns error when content or filename is missing."""
    mock_context = MagicMock(spec=ToolContext)
    
    # Missing content
    result = await save_artifact(mock_context, content="", filename="test.md")
    assert result["status"] == "error"
    assert "Missing required parameters" in result["error"]
    
    # Missing filename
    result = await save_artifact(mock_context, content="some content", filename="")
    assert result["status"] == "error"
    assert "Missing required parameters" in result["error"]


@pytest.mark.asyncio
async def test_save_artifact_success():
    """Test save_artifact successfully saves markdown content."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.save_artifact = AsyncMock(return_value=1)  # Version 1

    content = "## User Story\nAs a user..."
    filename = "user_story"  # no extension, should be appended with .md
    
    result = await save_artifact(mock_context, content=content, filename=filename)
    
    assert result["status"] == "success"
    assert result["filename"] == "user_story.md"
    assert result["version"] == 1
    assert "Successfully saved" in result["message"]
    
    # Verify save_artifact was called with expected arguments
    mock_context.save_artifact.assert_called_once()
    kwargs = mock_context.save_artifact.call_args[1]
    assert kwargs["filename"] == "user_story.md"
    # The artifact part should contain the encoded bytes
    assert kwargs["artifact"].inline_data.mime_type == "text/markdown"


@pytest.mark.asyncio
async def test_save_artifact_success_with_text_format():
    """Test save_artifact successfully saves text content with non-markdown format."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.save_artifact = AsyncMock(return_value=2)

    content = "Plain text content"
    filename = "story_notes.txt"
    
    result = await save_artifact(mock_context, content=content, filename=filename, format="text")
    
    assert result["status"] == "success"
    assert result["filename"] == "story_notes.txt"
    assert result["version"] == 2
    
    mock_context.save_artifact.assert_called_once()
    kwargs = mock_context.save_artifact.call_args[1]
    assert kwargs["filename"] == "story_notes.txt"
    assert kwargs["artifact"].inline_data.mime_type == "text/plain"


@pytest.mark.asyncio
async def test_save_artifact_value_error_unconfigured():
    """Test save_artifact handles ValueError when ArtifactService is not configured."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.save_artifact = AsyncMock(side_effect=ValueError("Service not available"))

    result = await save_artifact(mock_context, content="content", filename="test.md")
    
    assert result["status"] == "error"
    assert "ArtifactService not configured" in result["message"]
    assert "Service not available" in result["error"]


@pytest.mark.asyncio
async def test_save_artifact_unexpected_exception():
    """Test save_artifact handles unexpected generic exceptions."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.save_artifact = AsyncMock(side_effect=Exception("Database failure"))

    result = await save_artifact(mock_context, content="content", filename="test.md")
    
    assert result["status"] == "error"
    assert "An unexpected error occurred" in result["message"]
    assert "Database failure" in result["error"]
