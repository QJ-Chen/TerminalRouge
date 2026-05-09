import unittest

from game.app import create_game
from game.combat import attack_target
from game.items import equip_item


class ItemTest(unittest.TestCase):
    def test_equip_item_applies_weapon_attack_bonus(self):
        game = create_game(seed=2)
        sword = game.item_catalog["iron_sword"]
        start_attack = game.player.fighter.attack

        equip_item(game, sword)

        self.assertEqual(game.player.fighter.attack, start_attack + 2)
        self.assertEqual(game.player_equipment["weapon"].key, "iron_sword")

    def test_killing_enemy_can_award_item_drop_to_player(self):
        game = create_game(seed=2)
        enemy = next(entity for entity in game.entities if entity.name == "Goblin")
        enemy.position = game.player.position.moved(1, 0)
        enemy.fighter.hp = 1
        game.forced_drop_key = "iron_sword"

        attack_target(game, game.player, enemy)

        self.assertEqual(game.player_equipment["weapon"].key, "iron_sword")
        self.assertTrue(any("You equip Iron Sword" in entry for entry in game.message_log))


if __name__ == "__main__":
    unittest.main()
