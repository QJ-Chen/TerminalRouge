from game.models import GameState, Upgrade


UPGRADE_POOL = [
    Upgrade("power", "+1 attack"),
    Upgrade("guard", "+1 defense"),
    Upgrade("vigor", "+5 max hp"),
    Upgrade("training", "+25% xp from kills"),
    Upgrade("fortune", "+10% item drop rate"),
]


def grant_xp(game: GameState, amount: int) -> None:
    bonus = 0
    if getattr(game, "xp_bonus_multiplier", 1.0) > 1.0:
        bonus = int(amount * (game.xp_bonus_multiplier - 1.0))
    total = amount + bonus
    game.player_progress.xp += total
    game.message_log.append(f"You gain {total} xp.")
    if game.player_progress.xp >= game.player_progress.next_level_xp:
        game.mode = "level_up"
        game.pending_upgrades = UPGRADE_POOL[:3]


def apply_upgrade(game: GameState, index: int) -> None:
    choice = game.pending_upgrades[index]
    if choice.key == "power":
        game.player.fighter.attack += 1
    elif choice.key == "guard":
        game.player.fighter.defense += 1
    elif choice.key == "vigor":
        game.player.fighter.max_hp += 5
        game.player.fighter.hp += 5
    elif choice.key == "training":
        game.xp_bonus_multiplier = 1.25
    elif choice.key == "fortune":
        game.drop_rate_bonus = 0.10

    game.player.fighter.hp = game.player.fighter.max_hp
    game.player_progress.level += 1
    game.player_progress.xp -= game.player_progress.next_level_xp
    game.player_progress.next_level_xp += 5
    game.pending_upgrades = []
    game.mode = "playing"
    game.message_log.append(f"You chose {choice.label}.")
