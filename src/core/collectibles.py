from ptypes import Position, CollectibleType
import random
from pathfinder import PathFinder
class Collectibles:
    def __init__(self):
        self.items = {}
    def add(self, position: Position, collectible_type: CollectibleType):
        if position not in self.items:
            self.items[position] = collectible_type
            return True
        return False

    def collect(self, position: Position):
        return self.items.pop(position, None)
    def has_collectible(self, position):
        if position in self.items:
            return True
        return False

    def remaining(self):
        return len(self.items)
    def generate(self, maze, entry, exit, power_pellet_count=4, seed=None):
        
        pathfinder = PathFinder(maze)
        all_reachable_cells = pathfinder.reachable_cells(entry)
        if all_reachable_cells is None:
            raise ValueError("Invalid entry position")

        
        if type(power_pellet_count) is not int or power_pellet_count < 0:
            raise ValueError("Invalid power pellet count")
        self.items.clear()
        entry = Position(*entry)
        exit = Position(*exit)
        rng = random.Random(seed)

        eligible_cells = [
            Position(*cell)
            for cell in all_reachable_cells
            if cell != (entry.x, entry.y) and cell != (exit.x, exit.y)
        ]
        if power_pellet_count > len(eligible_cells):
            raise ValueError("Not enough eligible cells")
        power_positions = rng.sample(eligible_cells, power_pellet_count)
        for pp in power_positions:
            self.add(pp, CollectibleType.POWER_PELLET)
        for np in eligible_cells:
            if np not in self.items:
                self.add(np, CollectibleType.PELLET)
        return len(self.items)