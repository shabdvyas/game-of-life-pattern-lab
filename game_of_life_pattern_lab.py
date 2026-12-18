"""Conway's Game of Life: patterns, periods and random soups."""
import random
from dataclasses import dataclass, field

PATTERNS = {
    "glider": [(1,0),(2,1),(0,2),(1,2),(2,2)],
    "blinker": [(0,1),(1,1),(2,1)],
    "toad": [(1,0),(2,0),(3,0),(0,1),(1,1),(2,1)],
    "beacon": [(0,0),(1,0),(0,1),(3,2),(2,3),(3,3)],
    "block": [(0,0),(1,0),(0,1),(1,1)],
    "pulsar": [(x, y) for y in (0, 5, 7, 12) for x in (2,3,4,8,9,10)] +
              [(x, y) for x in (0, 5, 7, 12) for y in (2,3,4,8,9,10)],
    "r-pentomino": [(1,0),(2,0),(0,1),(1,1),(1,2)],
    "acorn": [(1,0),(3,1),(0,2),(1,2),(4,2),(5,2),(6,2)],
}

@dataclass
class Life:
    cells: set = field(default_factory=set)
    generation: int = 0
    @classmethod
    def from_pattern(cls, name, offset=(0, 0)):
        return cls({(x + offset[0], y + offset[1]) for x, y in PATTERNS[name]})
    @classmethod
    def soup(cls, width=30, height=18, density=0.22, seed=3):
        rng = random.Random(seed)
        return cls({(x, y) for x in range(width) for y in range(height)
                    if rng.random() < density})
    def neighbours(self, cell):
        x, y = cell
        return [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                if dx or dy]
    def step(self):
        counts = {}
        for cell in self.cells:
            for nxt in self.neighbours(cell):
                counts[nxt] = counts.get(nxt, 0) + 1
        self.cells = {cell for cell, n in counts.items()
                      if n == 3 or (n == 2 and cell in self.cells)}
        self.generation += 1
        return self
    def run(self, generations):
        for _ in range(generations):
            self.step()
        return self
    def normalised(self):
        if not self.cells:
            return frozenset()
        min_x = min(x for x, _ in self.cells)
        min_y = min(y for _, y in self.cells)
        return frozenset((x - min_x, y - min_y) for x, y in self.cells)
    def period(self, max_gens=60):
        """Detect still life (1) or oscillator period, ignoring drift."""
        seen = {}
        probe = Life(set(self.cells))
        for gen in range(max_gens + 1):
            key = probe.normalised()
            if key in seen:
                return gen - seen[key]
            seen[key] = gen
            probe.step()
        return None
    def bounding_box(self):
        if not self.cells:
            return (0, 0, 0, 0)
        xs = [x for x, _ in self.cells]; ys = [y for _, y in self.cells]
        return min(xs), min(ys), max(xs), max(ys)
    def render(self, width=44, height=20):
        grid = [[" "] * width for _ in range(height)]
        for x, y in self.cells:
            if 0 <= x < width and 0 <= y < height:
                grid[y][x] = "#"
        return "\n".join("".join(r).rstrip() for r in grid)

if __name__ == "__main__":
    for name in PATTERNS:
        life = Life.from_pattern(name)
        print(f"{name:<12} cells={len(life.cells):>3} period={life.period()}")
    glider = Life.from_pattern("glider", offset=(2, 2))
    print("\nGlider after 12 generations:")
    print(glider.run(12).render(width=24, height=14))
    soup = Life.soup(seed=3)
    start = len(soup.cells)
    soup.run(120)
    print(f"\nRandom soup: {start} cells -> {len(soup.cells)} after "
          f"{soup.generation} generations, box={soup.bounding_box()}")
