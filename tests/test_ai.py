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



class AggroRangeTest(unittest.TestCase):
    def test_goblin_does_not_chase_player_outside_aggro_range(self):
        game = create_game(seed=4)
        goblin = next(entity for entity in game.entities if entity.name == "Goblin")
        goblin.position = Position(game.player.position.x + 6, game.player.position.y)
        start = goblin.position

        run_monster_turns(game)

        self.assertNotEqual(goblin.position, Position(game.player.position.x + 5, game.player.position.y))
        self.assertNotEqual(goblin.position, start)

    def test_goblin_chases_player_inside_aggro_range(self):
        game = create_game(seed=4)
        goblin = next(entity for entity in game.entities if entity.name == "Goblin")
        goblin.position = Position(game.player.position.x + 4, game.player.position.y)

        run_monster_turns(game)

        self.assertEqual(goblin.position, Position(game.player.position.x + 3, game.player.position.y))

    def test_brute_ignores_player_at_distance_where_goblin_chases(self):
        game = create_game(seed=4)
        goblin = next(entity for entity in game.entities if entity.name == "Goblin")
        brute = next(entity for entity in game.entities if entity.name == "Brute")
        goblin.position = Position(game.player.position.x + 4, game.player.position.y)
        brute.position = Position(game.player.position.x + 2, game.player.position.y + 2)
        brute_start = brute.position

        run_monster_turns(game)

        self.assertEqual(goblin.position, Position(game.player.position.x + 3, game.player.position.y))
        self.assertNotEqual(brute.position, Position(brute_start.x - 1, brute_start.y))
        self.assertNotEqual(brute.position, brute_start)


    def test_wandering_can_choose_right_before_up_when_both_are_open(self):
        game = create_game(seed=4)
        goblin = next(entity for entity in game.entities if entity.name == "Goblin")
        goblin.position = Position(game.player.position.x + 6, game.player.position.y)
        saw_right_move = False

        for _ in range(20):
            goblin.position = Position(game.player.position.x + 6, game.player.position.y)
            run_monster_turns(game)
            if goblin.position == Position(game.player.position.x + 7, game.player.position.y):
                saw_right_move = True
                break

        self.assertTrue(saw_right_move)
