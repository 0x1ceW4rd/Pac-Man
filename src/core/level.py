from maze_adapter import Maze_Adapter
from pathfinder import PathFinder
from player import Player
from ptypes import Position
from collectibles import Collectibles
from ghost import Ghost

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
        self.ghosts = []
        self.generate_ghosts()
        self.collectibles = Collectibles()
        self.collectibles.generate(
            self.maze,
            self.entry,
            self.exit,
            seed=self.seed
        )
    def get_ghost_spawn_targets(self):
        positions = []
        positions.append(Position(self.width // 2, 0))
        positions.append(Position(self.width // 2, self.height - 1))
        positions.append(Position(0, self.height // 2))
        positions.append(Position(self.width - 1, self.height // 2))
        return positions

    def the_nearest_target(self, position, reachable_cells, used_positions):
        target = position
        available = [cell for cell in reachable_cells if cell not in used_positions]
        if not available:
            return None
        closest = min(
                        available,
                        key=lambda cell: (
                            abs(cell[0] - target.x) + abs(cell[1] - target.y),
                            cell[1],
                            cell[0]
                        )
                    )
        x, y = closest
        return Position(x, y)
    def generate_ghosts(self):
        used_positions = []
        ghosts = []
        pf = PathFinder(self.maze)
        reachable_cells = pf.reachable_cells(self.entry)
        targets = self.get_ghost_spawn_targets()

        for target in targets:
            spawn = self.the_nearest_target(target, reachable_cells, used_positions)

            if spawn is None:
                raise ValueError("Cannot find four distinct ghost spawn positions")

            ghosts.append(Ghost(spawn, self.maze))
            used_positions.append((spawn.x, spawn.y))

        if len(ghosts) != 4:
            raise ValueError("Level must have exactly four ghosts")

        self.ghosts = ghosts