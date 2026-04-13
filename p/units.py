import pygame

class Unit:
    def __init__(self, x, y, img_path, damage, health, scale_factor=1.5):
        self.grid_x, self.grid_y = x, y
        self.damage, self.health = damage, health
        self.scale_factor = scale_factor
        filename = img_path.split('/')[-1]
        self.player = int(filename.split('_')[0])
        self.color = (50, 150, 255) if self.player == 1 else (200, 50, 255)
        
        self.original_image = pygame.image.load(img_path).convert_alpha()
        self.pixel_x, self.pixel_y = 0.0, 0.0
        self.is_moving, self.move_progress = False, 0.0
        self.start_px, self.target_px = (0, 0), (0, 0)

    def get_valid_moves(self, units):
        moves = []
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            tx, ty = self.grid_x + dx, self.grid_y + dy
            if 0 <= tx < 11 and 0 <= ty < 11:
                if not any(u.grid_x == tx and u.grid_y == ty for u in units):
                    moves.append((tx, ty))
        return moves

    def get_attack_zones(self, units):
        zones = []
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            tx, ty = self.grid_x + dx, self.grid_y + dy
            target = next((u for u in units if u.grid_x == tx and u.grid_y == ty), None)
            if target and target.player != self.player:
                # Garlic check logic stays in subclasses usually, but we keep basic melee here
                zones.append([(tx, ty)])
        return zones

    def start_move(self, new_gx, new_gy, ts, ox, oy):
        self.start_px = (ox + self.grid_x * ts, oy + self.grid_y * ts)
        self.target_px = (ox + new_gx * ts, oy + new_gy * ts)
        self.grid_x, self.grid_y = new_gx, new_gy
        self.is_moving, self.move_progress = True, 0.0

    def update(self, dt):
        if self.is_moving:
            self.move_progress += dt * 3.0
            if self.move_progress >= 1.0:
                self.move_progress, self.is_moving = 1.0, False
            t = self.move_progress
            st = t * t * (3 - 2 * t)
            self.pixel_x = self.start_px[0] + (self.target_px[0] - self.start_px[0]) * st
            self.pixel_y = self.start_px[1] + (self.target_px[1] - self.start_px[1]) * st

    def draw(self, surface, ts, ox, oy):
        curr_x = self.pixel_x if self.is_moving else ox + self.grid_x * ts
        curr_y = self.pixel_y if self.is_moving else oy + self.grid_y * ts
        
        img_w, img_h = self.original_image.get_size()
        new_h = int(ts * self.scale_factor)
        new_w = int(new_h * (img_w / img_h))
        scaled = pygame.transform.scale(self.original_image, (new_w, new_h))
        rect = scaled.get_rect(midbottom=(curr_x + ts // 2, curr_y + ts))
        surface.blit(scaled, rect)

        # Health display
        font = pygame.font.SysFont("Arial", int(ts*0.35), bold=True)
        h_text = font.render(str(int(self.health)), True, (255, 255, 255))
        bg_rect = h_text.get_rect(bottomright=(curr_x + ts - 2, curr_y + ts - 2))
        pygame.draw.rect(surface, (0, 0, 0, 180), bg_rect.inflate(4, 2))
        surface.blit(h_text, bg_rect)