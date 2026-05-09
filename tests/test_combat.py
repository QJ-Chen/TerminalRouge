import unittest

from game.app import create_game
from game.combat import attack_target
from game.models import Position


class CombatTest(unittest.TestCase):
    def test_attack_target_reduces_enemy_hp_and_logs_message(self):
        game = create_game(seed=2)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)

        attack_target(game, game.player, enemy)

        self.assertLess(enemy.fighter.hp, enemy.fighter.max_hp)
        self.assertTrue(any("Player hits Goblin" in entry for entry in game.message_log))

    def test_attack_target_removes_dead_non_boss_enemy(self):
        game = create_game(seed=2)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)
        enemy.fighter.hp = 1

        attack_target(game, game.player, enemy)

        self.assertNotIn(enemy, game.entities)
        self.assertTrue(any("Goblin dies" in entry for entry in game.message_log))


if __name__ == "__main__":
    unittest.main()



class OutcomeTest(unittest.TestCase):
    def test_killing_boss_sets_victory_mode(self):
        game = create_game(seed=2)
        boss = next(entity for entity in game.entities if entity.is_boss)
        boss.position = game.player.position.moved(1, 0)
        boss.fighter.hp = 1

        attack_target(game, game.player, boss)

        self.assertEqual(game.mode, "victory")
        self.assertTrue(any("You defeated the boss" in entry for entry in game.message_log))

    def test_player_death_sets_defeat_mode(self):
        game = create_game(seed=2)
        boss = next(entity for entity in game.entities if entity.is_boss)
        game.player.fighter.hp = 1

        attack_target(game, boss, game.player)

        self.assertEqual(game.mode, "defeat")
        self.assertTrue(any("You died" in entry for entry in game.message_log))



class BossBalanceTest(unittest.TestCase):
    def test_player_with_basic_powerup_can_defeat_boss_in_direct_duel(self):
        game = create_game(seed=2)
        boss = next(entity for entity in game.entities if entity.is_boss)
        game.player.fighter.attack += 1
        game.player.fighter.max_hp += 5
        game.player.fighter.hp += 5

        rounds = 0
        while game.player.fighter.hp > 0 and boss.fighter.hp > 0 and rounds < 20:
            attack_target(game, game.player, boss)
            if boss.fighter.hp <= 0:
                break
            attack_target(game, boss, game.player)
            rounds += 1

        self.assertEqual(game.mode, "victory")
