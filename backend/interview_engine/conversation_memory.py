from dataclasses import dataclass, field
from typing import List


@dataclass
class Turn:
    speaker: str
    text: str


@dataclass
class ConversationMemory:
    """Simple in-memory representation used per-interview."""

    turns: List[Turn] = field(default_factory=list)

    def add_turn(self, speaker: str, text: str) -> None:
        self.turns.append(Turn(speaker=speaker, text=text))

    def to_text(self) -> str:
        return "\n".join(f"{t.speaker}: {t.text}" for t in self.turns)

