from game.models import GameState, Item


def build_item_catalog() -> dict[str, Item]:
    return {
        "iron_sword": Item("iron_sword", "Iron Sword", "weapon", attack_bonus=2),
        "guard_charm": Item("guard_charm", "Guard Charm", "amulet", defense_bonus=1),
        "vigor_charm": Item("vigor_charm", "Vigor Charm", "amulet", max_hp_bonus=4),
    }


def equip_item(game: GameState, item: Item) -> None:
    previous = game.player_equipment.get(item.slot)
    if previous is not None:
        game.player.fighter.attack -= previous.attack_bonus
        game.player.fighter.defense -= previous.defense_bonus
        game.player.fighter.max_hp -= previous.max_hp_bonus
        game.player.fighter.hp = min(game.player.fighter.hp, game.player.fighter.max_hp)

    game.player_equipment[item.slot] = item
    game.player.fighter.attack += item.attack_bonus
    game.player.fighter.defense += item.defense_bonus
    game.player.fighter.max_hp += item.max_hp_bonus
    game.player.fighter.hp += item.max_hp_bonus
    game.message_log.append(f"You equip {item.name}.")


def maybe_drop_item(game: GameState):
    if game.forced_drop_key is not None:
        return game.item_catalog[game.forced_drop_key]
    return None
