from maze_adapter import Maze_Adapter
from pathfinder import PathFinder
from player import Player
from ptypes import Position, Direction


class Level():
    def __init__(self, width, height, seed):
        self.width = width
        self.height = height
        self.seed = seed
        self.maze_adapter = Maze_Adapter(self.width, self.height, self.seed)
        self.maze = self.maze_adapter.maze
        self.entry = self.maze_adapter.entry
        self.exit = self.maze_adapter.exit
        self.player = Player(Position(*self.entry), self.maze)
        self.collectibles = Collectibles()
        self.collectibles.generate(
            self.maze,
            self.entry,
            self.exit,
            seed=self.seed
        )