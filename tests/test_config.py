import config
import pytest


def test_load_settings(mock_env):
    settings = config.load_settings()
    assert settings.environment == 'PROD'

def test_missing_settings(mock_env, monkeypatch):
    monkeypatch.setenv('ENVIRONMENT', 'TEST')

    with pytest.raises(ValueError, match='The FTP_DIR environment variable is missing'):
        config.load_settings()