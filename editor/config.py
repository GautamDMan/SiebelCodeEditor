import os
import ssl
from pathlib import Path

from dotenv import load_dotenv

PACKAGE = Path(__file__).parent
ROOT = PACKAGE.parent
STATIC = PACKAGE / "static"
load_dotenv(ROOT / ".env")


def names(var):
    return {n.strip().lower() for n in os.getenv(var, "").split(",") if n.strip()}


def tls(var):
    """TLS verification, using the CA file named by the environment variable if set."""
    ca = os.getenv(var)
    return ssl.create_default_context(cafile=ca) if ca else True
