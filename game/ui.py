import curses

from game.models import GameState


def build_frame_lines(game: GameState) -> list[str]:
    entity_positions = {(entity.position.x, entity.position.y): entity.char for entity in game.entities if entity.fighter.hp > 0}
    lines = []
    for y in range(game.game_map.height):
        row = ""
        for x in range(game.game_map.width):
            row += entity_positions.get((x, y), game.game_map.tiles[y][x])
        lines.append(row)

    lines.append("")
    lines.append(f"HP: {game.player.fighter.hp}/{game.player.fighter.max_hp}")
    lines.append(f"ATK: {game.player.fighter.attack}  DEF: {game.player.fighter.defense}")
    lines.append(f"LVL: {game.player_progress.level}  XP: {game.player_progress.xp}/{game.player_progress.next_level_xp}")
    lines.append("Equipment: " + ", ".join(f"{slot}={item.name}" for slot, item in game.player_equipment.items()) if game.player_equipment else "Equipment: none")
    enemy = game.adjacent_enemy()
    if enemy is None:
        lines.append("Enemy: none")
    else:
        lines.append("Enemy:")
        lines.append(enemy.name)
        lines.append(f"HP: {enemy.fighter.hp}/{enemy.fighter.max_hp}")
        lines.append(f"ATK: {enemy.fighter.attack}")
        lines.append(f"DEF: {enemy.fighter.defense}")
    lines.append("Log:")
    lines.extend(game.message_log[-5:])
    return lines


def draw_screen(stdscr, game: GameState) -> None:
    stdscr.erase()
    for index, line in enumerate(build_frame_lines(game)):
        stdscr.addstr(index, 0, line)
    stdscr.refresh()


def read_key(stdscr):
    return stdscr.getch()


def build_overlay_lines(game: GameState) -> list[str]:
    if game.mode == "level_up":
        return ["Choose an upgrade:"] + [f"{index + 1}. {upgrade.label}" for index, upgrade in enumerate(game.pending_upgrades)]
    if game.mode == "victory":
        return ["Victory! Press r to restart or q to quit."]
    if game.mode == "defeat":
        return ["You died. Press r to restart or q to quit."]
    return []
