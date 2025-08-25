"""Tests for the configuration system."""

import pytest
from unittest.mock import patch
from src.core.config import Settings


class TestSettings:
    """Test the Settings class."""
    
    def test_default_values(self):
        """Test that default values are set correctly."""
        with patch.dict('os.environ', {}):
            settings = Settings()
            
            assert settings.app_name == "AI Agent LangGraph"
            assert settings.app_version == "1.0.0"
            assert settings.app_env == "development"
            assert settings.debug is False
            assert settings.host == "0.0.0.0"
            assert settings.port == 8000
            assert settings.workers == 1
            assert settings.openai_model == "gpt-4o-mini"
            assert settings.openai_temperature == 0.7
            assert settings.max_agents == 20
            assert settings.log_level == "INFO"
    
    def test_environment_override(self):
        """Test that environment variables override defaults."""
        with patch.dict('os.environ', {
            'APP_NAME': 'Test App',
            'APP_ENV': 'production',
            'DEBUG': 'true',
            'PORT': '9000',
            'OPENAI_MODEL': 'gpt-4',
            'MAX_AGENTS': '50',
        }):
            settings = Settings()
            
            assert settings.app_name == "Test App"
            assert settings.app_env == "production"
            assert settings.debug is True
            assert settings.port == 9000
            assert settings.openai_model == "gpt-4"
            assert settings.max_agents == 50
    
    def test_required_openai_api_key(self):
        """Test that OpenAI API key is required."""
        with patch.dict('os.environ', {}):
            with pytest.raises(ValueError):
                Settings()
    
    def test_openai_api_key_set(self):
        """Test that OpenAI API key can be set."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key_123',
        }):
            settings = Settings()
            assert settings.openai_api_key == "test_key_123"
    
    def test_optional_redis_config(self):
        """Test that Redis configuration is optional."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key_123',
        }):
            settings = Settings()
            assert settings.redis_url is None
            assert settings.redis_ttl == 3600
    
    def test_redis_config_set(self):
        """Test that Redis configuration can be set."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key_123',
            'REDIS_URL': 'redis://test:6379',
            'REDIS_TTL': '7200',
        }):
            settings = Settings()
            assert settings.redis_url == "redis://test:6379"
            assert settings.redis_ttl == 7200
    
    def test_cors_origins_default(self):
        """Test that CORS origins default to wildcard."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key_123',
        }):
            settings = Settings()
            assert settings.cors_origins == ["*"]
    
    def test_cors_origins_custom(self):
        """Test that CORS origins can be customized."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key_123',
            'CORS_ORIGINS': '["http://localhost:3000", "https://example.com"]',
        }):
            settings = Settings()
            assert "http://localhost:3000" in settings.cors_origins
            assert "https://example.com" in settings.cors_origins
