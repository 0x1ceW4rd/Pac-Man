import sys
sys.path.insert(0, "src/core")

from level import Level

level = Level(20, 20, 42)
maze = level.maze

offsets = [
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1)
]

# 1. Check every cell and every adjacent connection.
for y in range(maze.height):
    for x in range(maze.width):
        current = (x, y)

        assert maze.cell_checker(current)

        for dx, dy in offsets:
            destination = (x + dx, y + dy)

            allowed = maze.mv_checker(current, destination)

            if maze.cell_checker(destination):
                reverse = maze.mv_checker(destination, current)
                assert allowed == reverse

            else:
                assert allowed is False

# 2. Non-adjacent movement must be rejected.
assert not maze.mv_checker((0, 0), (2, 0))
assert not maze.mv_checker((0, 0), (0, 2))

# 3. Invalid positions must be rejected.
assert not maze.cell_checker((-1, 0))
assert not maze.cell_checker((0, -1))
assert not maze.cell_checker((20, 0))
assert not maze.cell_checker((0, 20))

print("MAZE CONSISTENCY TEST PASSED")