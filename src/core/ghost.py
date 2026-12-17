from ptypes import GhostState, Direction, Position, GhostType
import random
from pathfinder import PathFinder
from maze import Maze
class Ghost:
    opposite_direction = {
                            Direction.UP : Direction.DOWN, Direction.LEFT : Direction.RIGHT, 
                            Direction.RIGHT :  Direction.LEFT, Direction.DOWN : Direction.UP
                        }
    def __init__(self, position, maze,ghost_type, patrol_points=None):
        self.position = position
        self.start_position = self.position
        self.maze = maze
        self.direction = Direction.NONE
        self.state = GhostState.NORMAL
        self.ghost_type = ghost_type
        self.current_waypoint = 0
        self.patrol_points = patrol_points if patrol_points is not None else []
        if not isinstance(ghost_type, GhostType):
            raise TypeError("ghost_type must be a GhostType")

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
        self.current_waypoint = 0
    
    
    def update(self, player_position, player_direction, power_active, chaser_position):
        if self.state == GhostState.NORMAL:
            if self.ghost_type == GhostType.CHASER:
                return self.move(self.chase_direction(player_position))
            elif self.ghost_type == GhostType.AMBUSHER:

                target = self.ambush_target(player_position, player_direction)
                direction = self.direction_to_target(target)
                if direction == Direction.NONE:
                    direction = self.chase_direction(player_position)
                return self.move(direction)
            elif self.ghost_type == GhostType.FLANKER:
                target = self.flanker_target(player_position, chaser_position)
                direction = self.direction_to_target(target)
                if direction == Direction.NONE:
                    direction = self.chase_direction(player_position)
                return self.move(direction)
            elif self.ghost_type == GhostType.PATROLLER:
                if self.is_player_near(player_position):
                    return self.move(self.chase_direction(player_position))
                return self.move(self.patrol_direction())

        elif self.state == GhostState.VULNERABLE:
            return self.move(self.run_from_pac(player_position))

        elif self.state == GhostState.EATEN:
            if self.position == self.start_position:
                if power_active:
                    self.state = GhostState.VULNERABLE
                else:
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
    def flanker_target(self, player_position, chaser_position):
        x,y = player_position.x, player_position.y
        cx, cy = chaser_position.x, chaser_position.y
        rx = x * 2 -cx
        ry = y*2 -cy
        return Position(rx, ry)


    def ambush_target(self, player_position, player_direction):
        x, y = player_position.x, player_position.y

        if player_direction == Direction.UP:
            return Position(x, y - 4)

        elif player_direction == Direction.DOWN:
            return Position(x, y + 4)

        elif player_direction == Direction.LEFT:
            return Position(x - 4, y)

        elif player_direction == Direction.RIGHT:
            return Position(x + 4, y)

        return Position(x, y)

    def direction_to_target(self, target_position):
        current = (self.position.x, self.position.y)
        target = (target_position.x, target_position.y)

        pf = PathFinder(self.maze)
        path = pf.bfs(current, target)
        if not path:
            return Direction.NONE
        return self._get_direction_to(path)

    def patrol_direction(self):
        target = self.patrol_points[self.current_waypoint]
        if self.position == target:
            self.current_waypoint = (self.current_waypoint + 1) % len(self.patrol_points)
            target = self.patrol_points[self.current_waypoint]

        return self.direction_to_target(target)
    def is_player_near(self, player_position):
        current = (self.position.x, self.position.y)
        target = (player_position.x, player_position.y)
        pf = PathFinder(self.maze)
        path = pf.bfs(current, target)
        if not path:
            return False

        if len(path) - 1 <= 5:
            return True
        return False