from maze_adapter import Maze_Adapter
from pathfinder import PathFinder
from player import Player
from ptypes import Position, GameState,GhostState,CollectibleType,Direction,GhostType
from collectibles import Collectibles
from ghost import Ghost
from level import Level
from score import Score
import time
import random

class Engin():
    ghosts_score_value = [200, 400, 800, 1600]
    def __init__(self, width, height, seed):
        self.width = width
        self.height = height
        self.seed = seed
        self.paused_at = None
        self.ghost_move_interval = 0.5
        self.last_ghost_move = time.monotonic()
        self.level = Level(width, height, seed)
        self.score = Score()
        self.transition_started_at = None
        self.transition_duration = 2
        self.lives = 3
        self.state = GameState.MENU
        self.ghosts_eaten_this_power = 0
        self.power_duration = 8
        self.power_started_at = None
        self.level_number = 1
        

    def update(self):
        if self.state == GameState.LEVEL_TRANSITION:
            elapsed = time.monotonic() - self.transition_started_at

            if elapsed >= self.transition_duration:
                self.start_next_level()

            return
        if self.state != GameState.PLAYING:
            return

        self.update_power_mode()

        now = time.monotonic()

        if now - self.last_ghost_move >= self.ghost_move_interval:
            power_active = self.power_started_at is not None
            chaser_position = self.level.get_ghost_position(GhostType.CHASER)
            for ghost in self.level.ghosts:
                ghost.update(self.level.player.position,self.level.player.direction, power_active,chaser_position)
            self.last_ghost_move = now
            if self.check_collisions():
                return
        

        if self.level.collectibles.remaining() == 0:
            self.complete_level()

    def start_next_level(self):
        self.level_number += 1

        new_seed = random.randint(0, 2**32 - 1)
        self.level = Level(self.width, self.height, new_seed)

        self.ghosts_eaten_this_power = 0
        self.power_started_at = None
        self.last_ghost_move = time.monotonic()

        self.transition_started_at = None
        self.state = GameState.PLAYING
    def update_power_mode(self):
        if self.power_started_at is None:
                    return
        elapsed = time.monotonic() - self.power_started_at
        if elapsed >= self.power_duration:
            for ghost in self.level.ghosts:
                if ghost.state == GhostState.VULNERABLE:
                    ghost.set_state(GhostState.NORMAL)
            self.ghosts_eaten_this_power = 0
            self.power_started_at = None


    def activate_power_mode(self):
        self.power_started_at = time.monotonic()
        self.ghosts_eaten_this_power = 0

        for ghost in self.level.ghosts:
            if ghost.state == GhostState.NORMAL:
                ghost.set_state(GhostState.VULNERABLE)

    def complete_level(self):
        self.state = GameState.LEVEL_TRANSITION
        self.transition_started_at = time.monotonic()

    def pause_game(self):
        if self.state != GameState.PLAYING:
            return False

        self.paused_at = time.monotonic()
        self.state = GameState.PAUSED
        return True
    def resume_game(self):
        if self.state != GameState.PAUSED:
            return False

        now = time.monotonic()
        paused_duration = now - self.paused_at

        self.last_ghost_move += paused_duration

        if self.power_started_at is not None:
            self.power_started_at += paused_duration

        self.state = GameState.PLAYING
        self.paused_at = None
        return True
    def start_game(self):
        if self.state != GameState.MENU:
            return False

        self.last_ghost_move = time.monotonic()
        self.state = GameState.PLAYING
        return True
    def get_level_data(self):
        return {
            "maze": {
                "width": self.level.maze.width,
                "height": self.level.maze.height,
                "cells": [
                    [int(cell) for cell in row]
                    for row in self.level.maze.cells
                ],
                "wall_bits": {
                    "UP": 1,
                    "RIGHT": 2,
                    "DOWN": 4,
                    "LEFT": 8
                }
            },
            "transition_duration": self.transition_duration
        }
    def get_snapshot(self):
        snap = {
            "state": self.state.name,
            "score": self.score.get_score(),
            "lives": self.lives,
            "level": self.level_number,

            "player": {
                "x": self.level.player.position.x,
                "y": self.level.player.position.y,
                "direction": self.level.player.direction.name
            },

            "ghosts": [
                {
                    "x": ghost.position.x,
                    "y": ghost.position.y,
                    "state": ghost.state.name,
                    "ghost_type": ghost.ghost_type.name
                }
                for ghost in self.level.ghosts
                
            ],

            "collectibles": [
                {
                    "x": position.x,
                    "y": position.y,
                    "type": collectible_type.name
                }
                for position, collectible_type
                in self.level.collectibles.items.items()
            ],
            
        }

        return snap

    def restart_game(self):
        self.score = Score()
        self.lives = 3
        self.ghosts_eaten_this_power = 0
        self.power_duration = 8
        self.power_started_at = None
        self.paused_at = None
        self.last_ghost_move = time.monotonic()
        self.transition_started_at = None
        self.level_number = 1

        self.level = Level(
            self.width,
            self.height,
            random.randint(0, 2**32 - 1)
        )

        self.state = GameState.PLAYING
    def handle_input(self, direction):
        if self.state != GameState.PLAYING:
            return False
        if self.level.player.move(direction):
            self.collect_item()
            self.check_collisions()
            return True
        return False
    def check_collisions(self):
        for ghost in self.level.ghosts:
            if ghost.position == self.level.player.position:
                if ghost.state == GhostState.NORMAL:
                    self.handle_player_death()
                    return True
                elif ghost.state == GhostState.VULNERABLE:
                    self.eat_ghost(ghost)
        return False

    def game_over(self):
        self.state = GameState.GAME_OVER
        self.power_started_at = None
        self.paused_at = None
        self.transition_started_at = None
        
    def handle_player_death(self):
        
        self.lives -= 1
        if self.lives <= 0:
            self.game_over()
            return
        self.level.player.reset()
        self.power_started_at = None
        self.ghosts_eaten_this_power = 0
        self.last_ghost_move = time.monotonic()
        for ghost in self.level.ghosts:
            ghost.reset()

        

    def collect_item(self):
        item = self.level.collectibles.collect(self.level.player.position)
        if  item is not None:
            if item == CollectibleType.PELLET:
                self.score.add_points(10)
            elif item == CollectibleType.POWER_PELLET:
                self.score.add_points(50)
                self.activate_power_mode()

    def eat_ghost(self, ghost):
        if ghost.state == GhostState.VULNERABLE:
            ghost.set_state(GhostState.EATEN)

            score_index = min(
                self.ghosts_eaten_this_power,
                len(self.ghosts_score_value) - 1
            )

            self.score.add_points(self.ghosts_score_value[score_index])
            self.ghosts_eaten_this_power += 1

