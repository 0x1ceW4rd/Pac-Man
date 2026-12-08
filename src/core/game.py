from maze_adapter import Maze_Adapter
from pathfinder import PathFinder
from player import Player
from ptypes import Position, GameState
from collectibles import Collectibles
from ghost import Ghost
from level import Level
from score import Score

class Engin():
    def __init__(self, width, height, seed):
        self.level = Level(width, height, seed)
        self.score = 0
        self.lives = 3
        self.state = GameState.MENU

    def update(self):
        if self.state == GameState.PLAYING:
            pass