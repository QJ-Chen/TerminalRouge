from dataclasses import dataclass, field


@dataclass(frozen=True)
class Position:
    x: int
    y: int

    def moved(self, dx: int, dy: int):
        return Position(self.x + dx, self.y + dy)


@dataclass
class Fighter:
    max_hp: int
    hp: int
    attack: int
    defense: int
    xp_reward: int


@dataclass
class Entity:
    name: str
    char: str
    position: Position
    blocks_movement: bool
    fighter: Fighter
    is_player: bool = False
    is_boss: bool = False
    aggro_range: int = 0


@dataclass
class Upgrade:
    key: str
    label: str


@dataclass(frozen=True)
class Item:
    key: str
    name: str
    slot: str
    attack_bonus: int = 0
    defense_bonus: int = 0
    max_hp_bonus: int = 0
    xp_bonus_multiplier: float = 0.0
    drop_rate_bonus: float = 0.0


@dataclass
class PlayerProgress:
    level: int = 1
    xp: int = 0
    next_level_xp: int = 10


@dataclass
class GameMap:
    width: int
    height: int
    tiles: list[list[str]]

    def is_walkable(self, position: Position) -> bool:
        return 0 <= position.x < self.width and 0 <= position.y < self.height and self.tiles[position.y][position.x] == "."


@dataclass
class GameState:
    mode: str
    game_map: GameMap
    player: Entity
    entities: list[Entity]
    message_log: list[str] = field(default_factory=list)
    player_progress: PlayerProgress = field(default_factory=PlayerProgress)
    pending_upgrades: list[Upgrade] = field(default_factory=list)
    xp_bonus_multiplier: float = 1.0
    drop_rate_bonus: float = 0.0
    item_catalog: dict[str, Item] = field(default_factory=dict)
    player_equipment: dict[str, Item] = field(default_factory=dict)
    forced_drop_key: str | None = None

    def entity_at(self, position: Position):
        for entity in self.entities:
            if entity.position == position and entity.fighter.hp > 0:
                return entity
        return None

    def remove_entity(self, entity):
        self.entities = [current for current in self.entities if current is not entity]

    def move_player(self, dx: int, dy: int) -> bool:
        destination = self.player.position.moved(dx, dy)
        if not self.game_map.is_walkable(destination):
            self.message_log.append("You bump into a wall.")
            return False
        target = self.entity_at(destination)
        if target is not None and target is not self.player:
            return False
        self.player.position = destination
        return True

    def handle_player_action(self, dx: int, dy: int) -> bool:
        from game.app import handle_player_action

        return handle_player_action(self, dx, dy)

    def adjacent_enemy(self):
        directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        for dx, dy in directions:
            target = self.entity_at(self.player.position.moved(dx, dy))
            if target is not None and not target.is_player:
                return target
        return None
