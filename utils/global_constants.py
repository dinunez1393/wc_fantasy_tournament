import os
from enum import Enum, auto
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
dotenv_path = BASE_DIR / '.env'
load_dotenv(dotenv_path)


class Indicators(Enum):
    """Enum class for global constants indicators."""
    # Environment variables
    DEBUG_MODE = auto()
    SECRET_KEY_DEBUG = auto()
    SECRET_KEY_PROD = auto()
    POSTGRES_DEFAULT = auto()
    SQLITE_DEFAULT = auto()
    DB_NAME_POSTGRES_GCP = auto()
    USER_POSTGRES_DB_GCP = auto()
    USER_PW_POSTGRES_DB_GCP = auto()
    HOST_POSTGRES_DB_GCP = auto()
    PORT_POSTGRES_DB_PORT = auto()
    PROD_HOST = auto()


class GlobalConstants:
    """Class with static methods for global constants."""

    @staticmethod
    def get_env_variable(indicator: Indicators) -> str | bool | int:
        """
        Static method to get an environment variable.
        :param indicator: Indicates what environment variable to get.
        :return: The environment variable.
        """
        if indicator is Indicators.DEBUG_MODE:
            return bool(int((os.getenv("DEBUG_MODE", "1"))))
        elif indicator is Indicators.SECRET_KEY_DEBUG:
            return os.getenv("SECRET_KEY_DEBUG")
        elif indicator is Indicators.SECRET_KEY_PROD:
            return os.getenv("SECRET_KEY_PROD")
        elif indicator is Indicators.POSTGRES_DEFAULT:
            return os.getenv("POSTGRES_DEFAULT")
        elif indicator is Indicators.SQLITE_DEFAULT:
            return os.getenv("SQLITE_DEFAULT")
        elif indicator is Indicators.DB_NAME_POSTGRES_GCP:
            return os.getenv("DB_NAME_POSTGRES_GCP")
        elif indicator is Indicators.USER_POSTGRES_DB_GCP:
            return os.getenv("USER_POSTGRES_DB_GCP")
        elif indicator is Indicators.USER_PW_POSTGRES_DB_GCP:
            return os.getenv("USER_PW_POSTGRES_DB_GCP")
        elif indicator is Indicators.HOST_POSTGRES_DB_GCP:
            return os.getenv("HOST_POSTGRES_DB_GCP")
        elif indicator is Indicators.PORT_POSTGRES_DB_PORT:
            return os.getenv("PORT_POSTGRES_DB_PORT")
        elif indicator is Indicators.PROD_HOST:
            return os.getenv("PROD_HOST")
        return -1
