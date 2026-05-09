from game.items import equip_item, maybe_drop_item
from game.models import Entity, GameState
from game.progression import grant_xp


def attack_target(game: GameState, attacker: Entity, defender: Entity) -> None:
    damage = max(1, attacker.fighter.attack - defender.fighter.defense)
    defender.fighter.hp -= damage
    game.message_log.append(f"{attacker.name} hits {defender.name} for {damage}.")
    if defender.fighter.hp > 0:
        return

    game.message_log.append(f"{defender.name} dies.")
    if defender.is_player:
        game.mode = "defeat"
        game.message_log.append("You died.")
        return

    game.remove_entity(defender)
    defeated_boss = defender.is_boss
    if defeated_boss:
        game.mode = "victory"
        game.message_log.append("You defeated the boss.")
    if attacker.is_player:
        grant_xp(game, defender.fighter.xp_reward)
        if defeated_boss:
            game.mode = "victory"
        dropped_item = maybe_drop_item(game)
        if dropped_item is not None:
            equip_item(game, dropped_item)
