from dataclasses import dataclass
from typing import Callable


@dataclass
class Command:
    name: str
    description: str
    handler: Callable


class CommandRegistry:
    def __init__(self):
        self._commands = {}

    def register(self, name, description, handler):
        name = name.lower().strip()

        if not name or not name.replace("_", "").isalnum():
            raise ValueError("Invalid command name")

        if name in self._commands:
            raise ValueError(f"Command already registered: {name}")

        self._commands[name] = Command(name, description, handler)

    def get(self, name):
        return self._commands.get(name.lower())

    def all(self):
        return sorted(self._commands.values(), key=lambda item: item.name)

    def execute(self, name, args):
        command = self.get(name)

        if command is None:
            return False

        command.handler(args)
        return True
