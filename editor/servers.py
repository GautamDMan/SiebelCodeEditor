"""Saved Siebel servers. Change the storage here."""
import json

from .config import ROOT

FILE = ROOT / "servers.json"


def load():
    return json.loads(FILE.read_text()) if FILE.exists() else {}


def save(data):
    FILE.write_text(json.dumps(data, indent=2))
