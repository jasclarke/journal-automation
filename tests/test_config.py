import config
import pytest

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setattr(config, 'load_dotenv', lambda *args, **kwargs: True)
    monkeypatch.delenv('FTP_DIR', raising=False)

    monkeypatch.setenv('FTP_HOST', 'localhost')
    monkeypatch.setenv('FTP_USERNAME', 'user')
    monkeypatch.setenv('FTP_PASSWORD', 'pass')
    monkeypatch.setenv('WPDM_API_KEY', '123456')
    monkeypatch.setenv('WPDM_API_URL', 'http://localhost/wpdm/api')
    monkeypatch.setenv('WPDM_PACKAGE_ICON', 'http://localhost/wpdm/api/icon.svg')
    monkeypatch.setenv('DOCS_PATH', './docs')
    monkeypatch.setenv('MERGED_DOC_PATH', './')
    monkeypatch.setenv('ENVIRONMENT', 'PROD')
    monkeypatch.setenv('RECIPIENT', 'Admin')
    monkeypatch.setenv('RECIPIENT_NAME', 'admin@test.com')

def test_load_settings(mock_env):
    settings = config.load_settings()
    assert settings.environment == 'PROD'

def test_missing_settings(mock_env, monkeypatch):
    monkeypatch.setenv('ENVIRONMENT', 'TEST')

    with pytest.raises(ValueError, match='The FTP_DIR environment variable is missing'):
        config.load_settings()