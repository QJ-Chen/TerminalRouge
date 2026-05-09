import unittest

from game.mapgen import generate_map


class GenerateMapTest(unittest.TestCase):
    def test_generate_map_creates_border_walls_and_walkable_floor(self):
        game_map, player_start, boss_start, monster_spawns = generate_map(width=30, height=18, seed=7)

        self.assertEqual(game_map.tiles[0][0], "#")
        self.assertEqual(game_map.tiles[1][1], ".")
        self.assertEqual(game_map.tiles[17][29], "#")
        self.assertNotEqual(player_start, boss_start)
        self.assertGreaterEqual(len(monster_spawns), 4)

    def test_generate_map_keeps_spawns_inside_walkable_tiles(self):
        game_map, player_start, boss_start, monster_spawns = generate_map(width=30, height=18, seed=11)

        points = [player_start, boss_start, *monster_spawns]
        for point in points:
            self.assertEqual(game_map.tiles[point.y][point.x], ".")


if __name__ == "__main__":
    unittest.main()
