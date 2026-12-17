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
    def generate(self, maze, entry, exit, power_pellet_count=4, seed=None, blocked_positions=None):
        
        pathfinder = PathFinder(maze)
        all_reachable_cells = pathfinder.reachable_cells(entry)

        if not all_reachable_cells:
            raise ValueError("No reachable cells found")

        if type(power_pellet_count) is not int or power_pellet_count < 0:
            raise ValueError("Invalid power pellet count")

        entry = Position(*entry)
        exit = Position(*exit)

        blocked_cells = {
            (entry.x, entry.y),
            (exit.x, exit.y)
        }

        if blocked_positions:
            for position in blocked_positions:
                blocked_cells.add((position.x, position.y))

        eligible_cells = [
            Position(*cell)
            for cell in all_reachable_cells
            if cell not in blocked_cells
        ]

        if power_pellet_count > len(eligible_cells):
            raise ValueError("Not enough eligible cells")

        self.items.clear()
        rng = random.Random(seed)

        power_positions = rng.sample(
            eligible_cells,
            power_pellet_count
        )

        for position in power_positions:
            self.add(position, CollectibleType.POWER_PELLET)

        for position in eligible_cells:
            if position not in self.items:
                self.add(position, CollectibleType.PELLET)

        return len(self.items)