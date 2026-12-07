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
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = f'{datetime.datetime.now().strftime('%d_%m_%y_%H_%M_%S')}.txt'


logger = logging.getLogger(__name__)

@dataclass(frozen=True)
class FtpConfig:
    ftp_host: str
    ftp_dir: Path|None
    ftp_username: str
    ftp_password: str
    key_file: Path|None
    cert_file: Path|None

@dataclass(frozen=True)
class WpdmConfig:
    wpdm_api_url: str
    wpdm_api_key: str
    wpdm_package_icon: str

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

    env = os.getenv("ENVIRONMENT", "PROD").strip().upper()
    if env not in {"PROD", "TEST"}:
        raise ValueError(f"ENVIRONMENT must be PROD or TEST, got '{env}'")

    settings = Settings(
        environment=_get_env('ENVIRONMENT'),
        ftp=FtpConfig(
            ftp_host=_get_env('FTP_HOST'),
            ftp_dir=Path(_get_env('FTP_DIR')) if env == "TEST" else None,
            ftp_username=_get_env('FTP_USERNAME'),
            ftp_password=_get_env('FTP_PASSWORD'),
            key_file=Path(_get_env("KEY_FILE")) if env == "TEST" else None,
            cert_file=Path(_get_env("CERT_FILE")) if env == "TEST" else None
        ),
        wpdm=WpdmConfig(
            wpdm_api_url=_get_env('WPDM_API_URL'),
            wpdm_api_key=_get_env('WPDM_API_KEY'),
            wpdm_package_icon=_get_env('WPDM_PACKAGE_ICON')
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