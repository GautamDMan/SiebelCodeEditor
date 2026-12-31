"""Workspace lifecycle. Add an Open Integration provider here after upgrading."""
from abc import ABC, abstractmethod


class WorkspaceProvider(ABC):
    @abstractmethod
    def info(self) -> dict: ...


class ManualProvider(WorkspaceProvider):
    """23.12: create, checkpoint and deliver in Web Tools."""

    def __init__(self, url=""):
        self.url = url

    def info(self):
        return {"mode": "manual", "url": self.url}
