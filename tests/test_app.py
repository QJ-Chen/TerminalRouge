import unittest

from main import create_game


class CreateGameTest(unittest.TestCase):
    def test_create_game_returns_fresh_state(self):
        game = create_game()

        self.assertEqual(game.mode, "playing")
        self.assertEqual(game.message_log, ["Defeat the boss."])
        self.assertIsNotNone(game.player)


if __name__ == "__main__":
    unittest.main()



class InitialSpawnTest(unittest.TestCase):
    def test_create_game_spawns_player_monsters_and_boss(self):
        game = create_game(seed=5)

        monster_names = [entity.name for entity in game.entities if not entity.is_player]
        self.assertIn("Goblin", monster_names)
        self.assertIn("Brute", monster_names)
        self.assertIn("Boss", monster_names)

    def test_boss_starts_flagged_as_boss(self):
        game = create_game(seed=5)

        bosses = [entity for entity in game.entities if entity.is_boss]
        self.assertEqual(len(bosses), 1)
        self.assertEqual(bosses[0].name, "Boss")


from game.models import Position


class MovementTest(unittest.TestCase):
    def test_move_player_updates_position_on_walkable_tile(self):
        game = create_game(seed=3)
        start = game.player.position

        moved = game.move_player(1, 0)

        self.assertTrue(moved)
        self.assertEqual(game.player.position, Position(start.x + 1, start.y))

    def test_move_player_rejects_wall_tiles(self):
        game = create_game(seed=3)
        game.player.position = Position(1, 1)

        moved = game.move_player(-1, 0)

        self.assertFalse(moved)
        self.assertEqual(game.player.position, Position(1, 1))



class PlayerActionTest(unittest.TestCase):
    def test_move_player_attacks_enemy_in_destination_tile(self):
        game = create_game(seed=3)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)
        enemy_hp = enemy.fighter.hp

        acted = game.handle_player_action(1, 0)

        self.assertTrue(acted)
        self.assertLess(enemy.fighter.hp, enemy_hp)

    def test_move_player_does_not_step_into_enemy_tile(self):
        game = create_game(seed=3)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)
        start = game.player.position

        game.handle_player_action(1, 0)

        self.assertEqual(game.player.position, start)



class ModeGateTest(unittest.TestCase):
    def test_handle_player_action_ignores_move_during_level_up(self):
        game = create_game(seed=3)
        game.mode = "level_up"
        start = game.player.position

        acted = game.handle_player_action(1, 0)

        self.assertFalse(acted)
        self.assertEqual(game.player.position, start)

    def test_handle_player_action_ignores_move_after_victory(self):
        game = create_game(seed=3)
        game.mode = "victory"
        start = game.player.position

        acted = game.handle_player_action(1, 0)

        self.assertFalse(acted)
        self.assertEqual(game.player.position, start)


from game.app import process_turn


class TurnSequenceTest(unittest.TestCase):
    def test_process_turn_runs_monsters_after_player_action(self):
        game = create_game(seed=6)
        monster = next(entity for entity in game.entities if entity.name == "Goblin")
        monster.position = game.player.position.moved(2, 0)

        process_turn(game, 1, 0)

        self.assertEqual(monster.position, game.player.position.moved(1, 0))


from game.ui import build_frame_lines


class FrameBuilderTest(unittest.TestCase):
    def test_build_frame_lines_contains_map_stats_and_log(self):
        game = create_game(seed=1)
        lines = build_frame_lines(game)

        self.assertTrue(any("@" in line for line in lines))
        self.assertTrue(any("HP:" in line for line in lines))
        self.assertTrue(any("Log:" in line for line in lines))


from game.models import Upgrade
from game.ui import build_overlay_lines


class OverlayBuilderTest(unittest.TestCase):
    def test_build_overlay_lines_shows_upgrade_choices(self):
        game = create_game(seed=1)
        game.mode = "level_up"
        game.pending_upgrades = [
            Upgrade("power", "+1 attack"),
            Upgrade("guard", "+1 defense"),
            Upgrade("vigor", "+5 max hp"),
        ]

        lines = build_overlay_lines(game)

        self.assertIn("Choose an upgrade:", lines[0])
        self.assertIn("1. +1 attack", lines[1])


from game.app import key_to_direction


class KeyMapTest(unittest.TestCase):
    def test_key_to_direction_supports_wasd(self):
        self.assertEqual(key_to_direction(ord("w")), (0, -1))
        self.assertEqual(key_to_direction(ord("a")), (-1, 0))
        self.assertEqual(key_to_direction(ord("s")), (0, 1))
        self.assertEqual(key_to_direction(ord("d")), (1, 0))

    def test_key_to_direction_returns_none_for_other_keys(self):
        self.assertIsNone(key_to_direction(ord("x")))



class EnemyPanelTest(unittest.TestCase):
    def test_build_frame_lines_shows_adjacent_enemy_stats(self):
        game = create_game(seed=1)
        brute = next(entity for entity in game.entities if entity.name == "Brute")
        brute.position = game.player.position.moved(1, 0)

        lines = build_frame_lines(game)
        joined = "\n".join(lines)

        self.assertIn("Enemy:", joined)
        self.assertIn("Brute", joined)
        self.assertIn("HP: 14/14", joined)
        self.assertIn("ATK: 5", joined)
        self.assertIn("DEF: 1", joined)

    def test_build_frame_lines_shows_enemy_none_without_adjacent_enemy(self):
        game = create_game(seed=1)

        lines = build_frame_lines(game)
        joined = "\n".join(lines)

        self.assertIn("Enemy: none", joined)

    def test_build_frame_lines_prefers_adjacent_enemy_in_up_right_down_left_order(self):
        game = create_game(seed=1)
        goblin = next(entity for entity in game.entities if entity.name == "Goblin")
        brute = next(entity for entity in game.entities if entity.name == "Brute")
        goblin.position = game.player.position.moved(1, 0)
        brute.position = game.player.position.moved(0, -1)

        lines = build_frame_lines(game)
        joined = "\n".join(lines)

        self.assertIn("Brute", joined)
