import json
import sys
from ptypes import Direction
from game import Engin

def handle_command(engine, command):
    if not isinstance(command, dict):
        return {"ok": False, "error": "Invalid command"}

    if "action" not in command:
        return {"ok": False, "error": "there is no action"}

    if not isinstance(command["action"], str):
        return {"ok": False, "error": "the action is not a string"}

    if command["action"] == "start":
        if not engine.start_game():
            return {"ok": False, "error": "Cannot start game"}
        return {
            "ok": True,
            "snapshot": engine.get_snapshot(),
            "level_data": engine.get_level_data()
        }

    elif command["action"] == "pause":
        if not engine.pause_game():
            return {
                "ok": False,
                "error": "Cannot pause: game is not playing"
            }
        return {
            "ok": True,
            "snapshot": engine.get_snapshot()
        }

    elif command["action"] == "resume":
        if not engine.resume_game():
            return {
                "ok": False,
                "error": "Cannot resume: game is not paused"
            }
        return {
            "ok": True,
            "snapshot": engine.get_snapshot()
        }

    elif command["action"] == "restart":
        engine.restart_game()
        return {
            "ok": True,
            "snapshot": engine.get_snapshot(),
            "level_data": engine.get_level_data()
        }

    elif command["action"] == "move":
        if "direction" not in command:
            return {"ok": False, "error": "Missing direction"}

        if not isinstance(command["direction"], str):
            return {"ok": False, "error": "Direction must be a string"}

        try:
            direction = Direction[command["direction"]]
        except KeyError:
            return {"ok": False, "error": "Invalid direction"}

        if direction == Direction.NONE:
            return {
                "ok": False,
                "error": "NONE is not a valid movement direction"
            }

        moved = engine.handle_input(direction)

        return {
            "ok": True,
            "moved": moved,
            "snapshot": engine.get_snapshot()
        }

    elif command["action"] == "tick":
        old_level = engine.level_number
        engine.update()

        response = {
            "ok": True,
            "snapshot": engine.get_snapshot()
        }

        if engine.level_number != old_level:
            response["level_data"] = engine.get_level_data()

        return response

    else:
        return {"ok": False, "error": "Invalid action"}
def main():
    engine = Engin(
        width=20,
        height=20,
        seed=42
    )
    for line in sys.stdin:
        if not line.strip():
            continue

        try:
            command = json.loads(line)

            response = handle_command(engine, command)
        except json.JSONDecodeError:
            response = {
                "ok":False,
                "error": "Invalid Json"
            }
        except Exception as error:
            print(
                f"Backend error: {error}",
                file=sys.stderr,
                flush=True
            )
            response = {
                "ok": False,
                "error": "Internal backend error"
            }
        print(json.dumps(response), flush=True)
if __name__ == "__main__":
    main()