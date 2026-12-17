from dataclasses import dataclass
from enum import Enum, auto


class Direction(Enum):
    """Represent the four possible movement directions."""

    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"
    NONE = "none"

class GhostState(Enum):
    NORMAL ="normal"
    VULNERABLE = "vulnerable"
    EATEN = "eaten"
class GhostType(Enum):
    CHASER = "chaser"
    AMBUSHER = "ambusher"
    FLANKER = "flanker"
    PATROLLER = "patroller"
class GameState(Enum):
    """Represent the global state of the game."""

    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    VICTORY = "victory"
    LEVEL_TRANSITION = auto()


class CollectibleType(Enum):
    PELLET = "pellet"
    POWER_PELLET = "power_pellet"

@dataclass(frozen=True)
class Position:
    """Represent a position inside the maze."""

    x: int
    y: int