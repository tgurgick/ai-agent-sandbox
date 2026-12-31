import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agents.common.model_manager import ModelManager, ModelType
from agents.common.security import SecurityUtils
import asyncio

@pytest.fixture
def mock_openai_response():
    """Fixture for mock OpenAI response."""
    return MagicMock(
        choices=[
            MagicMock(
                message=MagicMock(
                    content="Test completion"
                )
            )
        ]
    )

@pytest.fixture
def mock_client():
    client = MagicMock()
    client.chat.completions.create = AsyncMock()
    return client

@pytest.fixture
def model_manager(mock_client):
    """Fixture for ModelManager with test API key."""
    manager = ModelManager(
        model_type=ModelType.GPT35,
        api_key="test-api-key"
    )
    manager._client = mock_client
    return manager

@pytest.mark.asyncio
async def test_get_completion_success(model_manager, mock_client, mock_openai_response):
    """Test successful completion request."""
    mock_client.chat.completions.create.return_value = mock_openai_response
    result = await model_manager.get_completion("Test prompt")
    assert result == "Test completion"

@pytest.mark.asyncio
async def test_get_completion_security_validation(model_manager, mock_client, mock_openai_response):
    """Test security validation of API response."""
    # Mock a response with potentially dangerous content
    mock_openai_response.choices[0].message.content = "<script>alert('xss')</script>"
    mock_client.chat.completions.create.return_value = mock_openai_response
    with pytest.raises(ValueError, match="Invalid API response detected"):
        await model_manager.get_completion("Test prompt")

@pytest.mark.asyncio
async def test_get_completion_rate_limiting(model_manager, mock_client, mock_openai_response):
    """Test rate limiting functionality."""
    mock_client.chat.completions.create.return_value = mock_openai_response
    with patch('agents.common.model_manager.asyncio.sleep', new_callable=AsyncMock) as sleep_mock:
        await model_manager.get_completion("Test prompt 1")
        await model_manager.get_completion("Test prompt 2")
    sleep_mock.assert_awaited_once()
    assert mock_client.chat.completions.create.await_count == 2

@pytest.mark.asyncio
async def test_get_completion_timeout(model_manager, mock_client):
    """Test timeout handling."""
    mock_client.chat.completions.create.side_effect = asyncio.TimeoutError
    with pytest.raises(asyncio.TimeoutError):
        await model_manager.get_completion("Test prompt", timeout=0.1)

@pytest.mark.asyncio
async def test_get_completion_api_error(model_manager, mock_client):
    """Test API error handling."""
    mock_client.chat.completions.create.side_effect = Exception("API Error")
    with pytest.raises(Exception, match="API Error"):
        await model_manager.get_completion("Test prompt")

def test_simple_completion():
    """Test simple completion mode."""
    manager = ModelManager(model_type=ModelType.SIMPLE)
    result = manager._simple_completion("Test prompt")
    assert result == "Processed: Test prompt" 