# config.py
# Constants, file paths and environment varibales

import datetime
import logging
import os

from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / 'logs'
LOG_FILE = f'{datetime.datetime.now().strftime('%d_%m_%y_%H_%M_%S')}.txt'
TIMEOUT = 10

logger = logging.getLogger(__name__)

@dataclass(frozen=True)
class FtpConfig:
    host: str
    dir: Path|None
    username: str
    password: str
    key_file: Path|None
    cert_file: Path|None

@dataclass(frozen=True)
class WpdmConfig:
    api_url: str
    api_key: str
    package_icon: str

@dataclass(frozen=True)
class PathConfig:
    merged_doc_path: Path
    docs_path: Path

@dataclass(frozen=True)
class EmailConfig:
    recipient: str
    recipient_name: str

@dataclass(frozen=True)
class Settings:
    environment: str
    ftp: FtpConfig
    wpdm: WpdmConfig
    paths: PathConfig
    email: EmailConfig


def _check_dotenv() -> None:
    if load_dotenv():
        logging.debug('.env file found and has values.')
    else:
        logging.critical('.env file not found or has no environment variables are set.')
        raise FileNotFoundError('.env file error')
            
def _get_env(env_str: str) -> str:
    env = os.getenv(env_str)

    if not env:
        logger.critical(f'The {env_str} environment variable is missing.')
        raise ValueError(f'The {env_str} environment variable is missing.')

    return env
    
def load_settings() -> Settings:
    _check_dotenv()

    env = os.getenv("ENVIRONMENT", "TEST").strip().upper()
    if env not in {"PROD", "TEST"}:
        raise ValueError(f"ENVIRONMENT must be PROD or TEST, got '{env}'")

    settings = Settings(
        environment=env,
        ftp=FtpConfig(
            host=_get_env('FTP_HOST'),
            dir=Path(_get_env('FTP_DIR')) if env == "TEST" else None,
            username=_get_env('FTP_USERNAME'),
            password=_get_env('FTP_PASSWORD'),
            key_file=Path(_get_env("KEY_FILE")) if env == "TEST" else None,
            cert_file=Path(_get_env("CERT_FILE")) if env == "TEST" else None
        ),
        wpdm=WpdmConfig(
            api_url=_get_env('WPDM_API_URL'),
            api_key=_get_env('WPDM_API_KEY'),
            package_icon=_get_env('WPDM_PACKAGE_ICON')
        ),
        paths=PathConfig(
            merged_doc_path=Path(_get_env('MERGED_DOC_PATH')),
            docs_path=Path(_get_env('DOCS_PATH'))
        ),
        email=EmailConfig(
            recipient=_get_env('RECIPIENT'),
            recipient_name=_get_env('RECIPIENT_NAME')
        )
    )

    logger.info('Environment variables loaded.')
    return settings