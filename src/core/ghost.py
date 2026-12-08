from ptypes import GhostState, Direction, Position
import random
from pathfinder import PathFinder
from maze import Maze
class Ghost:
    opposite_direction = {
                            Direction.UP : Direction.DOWN, Direction.LEFT : Direction.RIGHT, 
                            Direction.RIGHT :  Direction.LEFT, Direction.DOWN : Direction.UP
                        }
    def __init__(self, position, maze):
        self.position = position
        self.start_position = self.position
        self.maze = maze
        self.direction = Direction.NONE
        self.state = GhostState.NORMAL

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
    
    
    def get_valid_directions(self):
        valid_directions = []
        directions = [
            Direction.RIGHT,
            Direction.LEFT,
            Direction.UP,
            Direction.DOWN
        ]
        current = (self.position.x, self.position.y)
        for di in directions:
            destination = self._get_destination(di)
            
            target = (destination.x, destination.y)
            if self.maze.mv_checker(current, target):
                valid_directions.append(di)
        return valid_directions
    
    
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
    
    
    def reset(self):
        self.position = self.start_position
        self.direction = Direction.NONE
        self.state = GhostState.NORMAL
    
    
    def update(self, player_position):
        if self.state == GhostState.NORMAL:
            return self.move(self.chase_direction(player_position))

        elif self.state == GhostState.VULNERABLE:
            return self.move(self.run_from_pac(player_position))

        elif self.state == GhostState.EATEN:
            if self.position == self.start_position:
                self.state = GhostState.NORMAL
            else:
                return self.move(self.return_home())
    
    
    def set_state(self, state):
        if not isinstance(state, GhostState):
            raise TypeError("invalid dummy")
        self.state = state
    
    
    def choose_direction(self):
        directions = self.get_valid_directions()
        if not directions:
            return Direction.NONE
        if  self.direction == Direction.NONE:
                valid_directions = directions
        else :   
            opposite = self.opposite_direction[self.direction]
            valid_directions = [l for l in directions if l is not opposite]
        if not valid_directions:
            valid_directions = directions
        the_choice = random.choice(valid_directions)
        return the_choice
    
    
    def _get_direction_to(self, path):
        if not path or len(path) < 2:
          return Direction.NONE  
        current = path[0]
        next_position = path[1]
        direction_name = self.maze.direction(current, next_position)
        direction = Direction[direction_name]
        return direction
    
    
    def chase_direction(self, player_position):
        current = (self.position.x, self.position.y)
        target = (player_position.x, player_position.y)
        pf = PathFinder(self.maze)
        return  self._get_direction_to(pf.bfs(current, target))

    def return_home(self):
        return self.chase_direction(self.start_position)

    def run_from_pac(self, player_position):
        destinations = []
        px, py = (player_position.x, player_position.y)
        directions = self.get_valid_directions()
        if not directions:
            return Direction.NONE
        for di in directions:
            destinations.append(self._get_destination(di))
        how_far = []
    
        for des in destinations:
            distance =  abs(des.x - px) + abs(des.y - py)
            how_far.append(distance)
        return directions[how_far.index(max(how_far))]
