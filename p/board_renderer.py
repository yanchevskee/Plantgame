import pygame

class BoardRenderer:
    def __init__(self):
        self.bg = pygame.image.load('sprites/bg.jpg').convert()
        self.t1 = pygame.image.load('sprites/tile1.JPG').convert()
        self.t2 = pygame.image.load('sprites/tile2.JPG').convert()

    def render(self, surface, grid_data, ts, ox, oy):
        win_w, win_h = surface.get_size()
        # Render BG
        surface.blit(pygame.transform.scale(self.bg, (win_w, win_h)), (0, 0))
        
        # Render Tiles
        for y in range(11):
            for x in range(11):
                img = self.t1 if grid_data[y][x] == 0 else self.t2
                surface.blit(pygame.transform.scale(img, (ts, ts)), (ox + x * ts, oy + y * ts))
                