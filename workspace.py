"""Workspace lifecycle. Add an Open Integration provider here after upgrading."""
import os
from abc import ABC, abstractmethod


class WorkspaceProvider(ABC):
    @abstractmethod
    def info(self) -> dict: ...


class ManualProvider(WorkspaceProvider):
    """23.12: create, checkpoint and deliver in Web Tools."""

    def info(self):
        return {"mode": "manual", "url": os.getenv("SIEBEL_WEBTOOLS_URL", "")}
