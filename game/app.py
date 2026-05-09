import curses

from game.ai import run_monster_turns
from game.combat import attack_target
from game.items import build_item_catalog
from game.mapgen import generate_map
from game.models import Entity, Fighter, GameState
from game.progression import apply_upgrade
from game.ui import build_overlay_lines, draw_screen, read_key


def _build_monster(name, char, position, hp, attack, defense, xp_reward, is_boss=False, aggro_range=0):
    return Entity(
        name=name,
        char=char,
        position=position,
        blocks_movement=True,
        fighter=Fighter(max_hp=hp, hp=hp, attack=attack, defense=defense, xp_reward=xp_reward),
        is_boss=is_boss,
        aggro_range=aggro_range,
    )


def create_game(seed: int | None = None):
    game_map, player_start, boss_start, monster_spawns = generate_map(width=30, height=18, seed=seed)
    player = Entity(
        name="Player",
        char="@",
        position=player_start,
        blocks_movement=True,
        fighter=Fighter(max_hp=20, hp=20, attack=5, defense=2, xp_reward=0),
        is_player=True,
    )
    monsters = [
        _build_monster("Goblin", "g", monster_spawns[0], 8, 3, 0, 5, aggro_range=4),
        _build_monster("Goblin", "g", monster_spawns[1], 8, 3, 0, 5, aggro_range=4),
        _build_monster("Goblin", "g", monster_spawns[2], 8, 3, 0, 5, aggro_range=4),
        _build_monster("Brute", "B", monster_spawns[3], 14, 5, 1, 10, aggro_range=3),
        _build_monster("Brute", "B", monster_spawns[4], 14, 5, 1, 10, aggro_range=3),
        _build_monster("Boss", "M", boss_start, 16, 5, 1, 20, is_boss=True, aggro_range=6),
    ]
    item_catalog = build_item_catalog()
    game = GameState(
        mode="playing",
        game_map=game_map,
        player=player,
        entities=[player, *monsters],
        message_log=["Defeat the boss."],
        item_catalog=item_catalog,
        player_equipment={},
    )
    return game


def handle_player_action(game: GameState, dx: int, dy: int) -> bool:
    if game.mode != "playing":
        return False
    destination = game.player.position.moved(dx, dy)
    target = game.entity_at(destination)
    if target is not None and target is not game.player:
        attack_target(game, game.player, target)
        return True
    return game.move_player(dx, dy)


def process_turn(game: GameState, dx: int, dy: int) -> bool:
    acted = handle_player_action(game, dx, dy)
    if acted and game.mode == "playing":
        run_monster_turns(game)
    return acted


def handle_menu_input(game: GameState, key: int) -> bool:
    if game.mode == "level_up" and key in (ord("1"), ord("2"), ord("3")):
        apply_upgrade(game, key - ord("1"))
        return True
    return False


def key_to_direction(key: int):
    return {
        ord("w"): (0, -1),
        curses.KEY_UP: (0, -1),
        ord("s"): (0, 1),
        curses.KEY_DOWN: (0, 1),
        ord("a"): (-1, 0),
        curses.KEY_LEFT: (-1, 0),
        ord("d"): (1, 0),
        curses.KEY_RIGHT: (1, 0),
    }.get(key)


def run_curses_game(stdscr) -> None:
    curses.curs_set(0)
    stdscr.keypad(True)
    game = create_game()
    while True:
        draw_screen(stdscr, game)
        overlay_lines = build_overlay_lines(game)
        for index, line in enumerate(overlay_lines):
            stdscr.addstr(index, 35, line)
        stdscr.refresh()

        key = read_key(stdscr)
        if key == ord("q"):
            break
        if key == ord("r") and game.mode in {"victory", "defeat"}:
            game = create_game()
            continue
        if handle_menu_input(game, key):
            continue
        direction = key_to_direction(key)
        if direction is not None:
            process_turn(game, direction[0], direction[1])
