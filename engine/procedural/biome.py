from engine.math.vec2 import Vec2
from engine.procedural.noise import NoiseGenerator

__all__ = ["Biome", "BiomeMapper"]


class Biome:
    __slots__ = ("name", "color", "tile_types", "density")

    def __init__(self, name: str, color, tile_types: dict[str, float], density: float = 1.0) -> None:
        self.name = name
        self.color = color
        self.tile_types = tile_types
        self.density = density


class BiomeMapper:
    __slots__ = ("_biomes", "_noise_gen")

    def __init__(self, noise_gen: NoiseGenerator) -> None:
        self._biomes: list[Biome] = []
        self._noise_gen = noise_gen

    def add_biome(self, biome: Biome, moisture_range: tuple, elevation_range: tuple) -> None:
        self._biomes.append((biome, moisture_range, elevation_range))

    def get_biome(self, elevation: float, moisture: float) -> Biome:
        for biome, moist_range, elev_range in self._biomes:
            in_moist = moist_range[0] <= moisture <= moist_range[1]
            in_elev = elev_range[0] <= elevation <= elev_range[1]
            if in_moist and in_elev:
                return biome
        if self._biomes:
            return self._biomes[0][0]
        return Biome("void", (0, 0, 0), {"void": 1.0})

    def generate_world(self, width: int, height: int, scale: float = 0.03) -> list[list[str]]:
        elevation_map = self._noise_gen.heightmap(width, height, scale=scale, octaves=4)
        moisture_map = self._noise_gen.heightmap(width, height, scale=scale * 2.0, octaves=3)
        result = []
        for y in range(height):
            row = []
            for x in range(width):
                elev = elevation_map[y][x]
                moist = moisture_map[y][x]
                biome = self.get_biome(elev, moist)
                total = sum(biome.tile_types.values())
                if total == 0.0:
                    row.append(list(biome.tile_types.keys())[0] if biome.tile_types else "empty")
                else:
                    roll = (x * 65535 + y) % int(total * 100)
                    cumulative = 0.0
                    chosen = list(biome.tile_types.keys())[0]
                    for tile_name, weight in biome.tile_types.items():
                        cumulative += weight * 100
                        if roll < cumulative:
                            chosen = tile_name
                            break
                    row.append(chosen)
            result.append(row)
        return result
