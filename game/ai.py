from game.combat import attack_target
from game.models import GameState, Position


def run_monster_turns(game: GameState) -> None:
    for entity in list(game.entities):
        if entity.is_player or entity.fighter.hp <= 0:
            continue

        dx = game.player.position.x - entity.position.x
        dy = game.player.position.y - entity.position.y
        if abs(dx) + abs(dy) == 1:
            attack_target(game, entity, game.player)
            continue

        step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
        step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
        candidate = Position(entity.position.x + step_x, entity.position.y + step_y)
        if game.game_map.is_walkable(candidate) and game.entity_at(candidate) is None:
            entity.position = candidate
