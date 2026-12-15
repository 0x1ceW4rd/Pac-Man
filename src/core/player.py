from ptypes import Position, Direction

class Player:
    def __init__(self, position, maze):
        self.start_position = position
        self.position = position
        self.maze = maze
        self.direction = Direction.NONE

    def move(self, direction):
        if not isinstance(direction, Direction):
            raise TypeError("direction must be a Direction")
        destination =  self._get_destination(direction)
        if destination is None:
            return False
        current  = (self.position.x, self.position.y)
        target = (destination.x, destination.y)
        if self.maze.mv_checker(current, target):
            self.position = destination
            self.direction = direction
            return True
        return False
    def reset(self):
        self.position = self.start_position
        self.direction = Direction.NONE
    
    def _get_destination(self, direction):
        displacements = {
            Direction.RIGHT: (1, 0),
            Direction.LEFT: (-1, 0),
            Direction.UP: (0, -1),
            Direction.DOWN: (0, 1)
        }
        if direction == Direction.NONE:
            return None
        if direction not in  displacements:
            raise TypeError("invalid direction")
        dx, dy = displacements[direction]
        result = Position(dx + self.position.x, dy + self.position.y)
        return result

            
        