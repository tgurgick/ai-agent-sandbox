import pytest
from agents.common.model_manager import ModelManager, ModelType

def test_model_manager_initialization():
    """Test basic ModelManager initialization"""
    manager = ModelManager(ModelType.SIMPLE)
    assert manager.model_type == ModelType.SIMPLE
    
def test_model_manager_api_key_validation(monkeypatch):
    """Test API key validation"""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr("agents.common.config.load_dotenv", lambda *a, **k: None)
    with pytest.raises(ValueError):
        ModelManager(ModelType.GPT35)  # Should raise error without API key
        
@pytest.mark.asyncio
async def test_simple_completion():
    """Test simple completion functionality"""
    manager = ModelManager(ModelType.SIMPLE)
    result = await manager.get_completion("test prompt")
    assert isinstance(result, str)
    assert result == "Processed: test prompt"