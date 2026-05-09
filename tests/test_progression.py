import unittest

from game.app import create_game
from game.combat import attack_target


class ProgressionTest(unittest.TestCase):
    def test_killing_enemy_grants_xp_to_player(self):
        game = create_game(seed=2)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)
        enemy.fighter.hp = 1

        attack_target(game, game.player, enemy)

        self.assertEqual(game.player_progress.xp, 5)

    def test_player_enters_level_up_mode_when_threshold_reached(self):
        game = create_game(seed=2)
        enemy = next(entity for entity in game.entities if entity.name == "Brute")
        enemy.position = game.player.position.moved(1, 0)
        enemy.fighter.hp = 1
        game.player_progress.xp = 8

        attack_target(game, game.player, enemy)

        self.assertEqual(game.mode, "level_up")
        self.assertEqual(len(game.pending_upgrades), 3)


if __name__ == "__main__":
    unittest.main()


from game.progression import apply_upgrade


class UpgradeChoiceTest(unittest.TestCase):
    def test_apply_power_upgrade_increases_attack_and_resumes_play(self):
        game = create_game(seed=2)
        game.mode = "level_up"
        game.pending_upgrades = [
            type("UpgradeChoice", (), {"key": "power", "label": "+1 attack"})(),
            type("UpgradeChoice", (), {"key": "guard", "label": "+1 defense"})(),
            type("UpgradeChoice", (), {"key": "vigor", "label": "+5 max hp"})(),
        ]
        start_attack = game.player.fighter.attack

        apply_upgrade(game, 0)

        self.assertEqual(game.player.fighter.attack, start_attack + 1)
        self.assertEqual(game.mode, "playing")
        self.assertEqual(game.player_progress.level, 2)

    def test_apply_vigor_upgrade_increases_max_hp_and_current_hp(self):
        game = create_game(seed=2)
        game.mode = "level_up"
        game.pending_upgrades = [
            type("UpgradeChoice", (), {"key": "vigor", "label": "+5 max hp"})(),
            type("UpgradeChoice", (), {"key": "guard", "label": "+1 defense"})(),
            type("UpgradeChoice", (), {"key": "power", "label": "+1 attack"})(),
        ]

        apply_upgrade(game, 0)

        self.assertEqual(game.player.fighter.max_hp, 25)
        self.assertEqual(game.player.fighter.hp, 25)


from game.app import handle_menu_input
from game.models import Upgrade


class UpgradeInputTest(unittest.TestCase):
    def test_handle_menu_input_applies_first_upgrade(self):
        game = create_game(seed=1)
        game.mode = "level_up"
        game.pending_upgrades = [
            Upgrade("power", "+1 attack"),
            Upgrade("guard", "+1 defense"),
            Upgrade("vigor", "+5 max hp"),
        ]
        start_attack = game.player.fighter.attack

        handled = handle_menu_input(game, ord("1"))

        self.assertTrue(handled)
        self.assertEqual(game.player.fighter.attack, start_attack + 1)
        self.assertEqual(game.mode, "playing")



class LevelUpRecoveryTest(unittest.TestCase):
    def test_apply_power_upgrade_restores_player_to_full_health(self):
        game = create_game(seed=2)
        game.mode = "level_up"
        game.player.fighter.hp = 3
        game.pending_upgrades = [
            Upgrade("power", "+1 attack"),
            Upgrade("guard", "+1 defense"),
            Upgrade("vigor", "+5 max hp"),
        ]

        apply_upgrade(game, 0)

        self.assertEqual(game.player.fighter.hp, game.player.fighter.max_hp)
