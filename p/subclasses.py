from units import Unit

class Corn(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_corn.png', 3, 1)
        self.name = "Corn"
        self.ability_desc = "Ranged: Can attack any single enemy in a 5x5 square"
    def get_attack_zones(self, units):
        zones = []
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                tx, ty = self.grid_x + dx, self.grid_y + dy
                if next((u for u in units if u.grid_x == tx and u.grid_y == ty), None):
                    zones.append([(tx, ty)])
        return zones


class Coconut(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_coconut.png', 3, 2)
        self.name = "Coconut"
        self.ability_desc = "Bombard: Blast an entire row or column ahead"
    def get_attack_zones(self, units):
        zones = []
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            line = []
            for i in range(1, 11):
                tx, ty = self.grid_x + dx*i, self.grid_y + dy*i
                if 0 <= tx < 11 and 0 <= ty < 11: line.append((tx, ty))
                else: break
            if line: zones.append(line)
        return zones

class Pepper(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_pepper.png', 6, 4)
        self.name = "Pepper"
        self.ability_desc = "Flamethrower: Blast all units in a surrounding 3x3 area"
    def get_attack_zones(self, units):
        ring = [(self.grid_x + dx, self.grid_y + dy) for dx in [-1,0,1] for dy in [-1,0,1] if not (dx==0 and dy==0)]
        valid_ring = [(tx, ty) for tx, ty in ring if 0 <= tx < 11 and 0 <= ty < 11]
        return [valid_ring]

class Potato(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_potato.png', 3, 4)
        self.name = "Potato"
        self.ability_desc = "Burrow: Relocate to any lonely tile"
    def get_valid_moves(self, units):
        moves = []
        for ty in range(11):
            for tx in range(11):
                if any(u.grid_x == tx and u.grid_y == ty for u in units): continue
                safe = True
                for dx in [-1,0,1]:
                    for dy in [-1,0,1]:
                        nx, ny = tx+dx, ty+dy
                        neighbor = next((u for u in units if u.grid_x==nx and u.grid_y==ny), None)
                        if neighbor and neighbor.player != self.player: safe = False
                if safe: moves.append((tx, ty))
        return moves

class Pineapple(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_pineapple.png', 1, 4)
        self.name = "Pineapple"
        self.ability_desc = "He's broken don't use him lol"
    def get_attack_zones(self, units):
        zones = []
        for dx in [-1,0,1]:
            for dy in [-1,0,1]:
                if dx==0 and dy==0: continue
                tx, ty = self.grid_x + dx, self.grid_y + dy
                if next((u for u in units if u.grid_x==tx and u.grid_y==ty), None):
                    zones.append([(tx, ty)])
        return zones

class Lemon(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_lemon.png', 9, 9)
        self.name = "Lemon"
        self.ability_desc = "M.A.D.: Kill all units, including self in a 7x7 square"
    def get_attack_zones(self, units):
        zone = [(self.grid_x + dx, self.grid_y + dy) for dx in range(-3,4) for dy in range(-3,4)]
        valid_zone = [(tx, ty) for tx, ty in zone if 0 <= tx < 11 and 0 <= ty < 11]
        return [valid_zone]




class Melon(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_melon.png', 1, 9)
        self.name = "Melon"
        self.ability_desc = "Shield: Attackers must target melon given the choice"


class Garlic(Unit):
    def __init__(self, x, y, p): 
        super().__init__(x, y, f'sprites/{p}_garlic.png', 3, 3)
        self.name = "Garlic"
        self.ability_desc = "Odor: Cannot be attacked when in proximty to enemy"

