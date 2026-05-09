import random

from game.models import GameMap, Position


def generate_map(width: int, height: int, seed: int | None = None):
    rng = random.Random(seed)
    tiles = [["#" for _ in range(width)] for _ in range(height)]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            tiles[y][x] = "."

    game_map = GameMap(width=width, height=height, tiles=tiles)
    player_start = Position(2, 2)
    boss_start = Position(width - 3, height - 3)

    spawn_pool = [
        Position(x, y)
        for y in range(2, height - 2)
        for x in range(2, width - 2)
        if Position(x, y) not in {player_start, boss_start}
    ]
    rng.shuffle(spawn_pool)
    monster_spawns = spawn_pool[:6]
    return game_map, player_start, boss_start, monster_spawns
