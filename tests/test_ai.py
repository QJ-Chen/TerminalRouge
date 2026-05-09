import unittest

from game.app import create_game, run_monster_turns
from game.models import Position


class MonsterTurnTest(unittest.TestCase):
    def test_monster_moves_one_step_toward_player_when_not_adjacent(self):
        game = create_game(seed=4)
        monster = next(entity for entity in game.entities if entity.name == "Goblin")
        monster.position = Position(game.player.position.x + 3, game.player.position.y)

        run_monster_turns(game)

        self.assertEqual(monster.position, Position(game.player.position.x + 2, game.player.position.y))

    def test_monster_attacks_player_when_adjacent(self):
        game = create_game(seed=4)
        monster = next(entity for entity in game.entities if entity.name == "Goblin")
        monster.position = Position(game.player.position.x + 1, game.player.position.y)
        starting_hp = game.player.fighter.hp

        run_monster_turns(game)

        self.assertLess(game.player.fighter.hp, starting_hp)


if __name__ == "__main__":
    unittest.main()
