import pygame

class UIRenderer:
    def __init__(self):
        self.font_main = pygame.font.SysFont("Arial", 30, bold=True)
        self.font_side = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_desc = pygame.font.SysFont("Arial", 18)

    def draw_turn_bar(self, surface, current_turn, win_w):
        color = (50, 150, 255) if current_turn == 1 else (200, 50, 255)
        text = self.font_main.render(f"PLAYER {current_turn}'S TURN", True, color)
        surface.blit(text, (win_w // 2 - text.get_width() // 2, 20))

    def draw_sidebar(self, surface, unit, win_w, win_h):
        if not unit: return
        
        # Sidebar Dimensions
        sb_w = 250
        rect = pygame.Rect(win_w - sb_w, 0, sb_w, win_h)
        pygame.draw.rect(surface, (40, 40, 45), rect)
        pygame.draw.line(surface, (100, 100, 100), (win_w - sb_w, 0), (win_w - sb_w, win_h), 2)

        # Unit Info
        padding = 20
        y_offset = 100
        
        title = self.font_main.render(unit.name, True, (255, 255, 255))
        surface.blit(title, (win_w - sb_w + padding, y_offset))
        
        y_offset += 50
        stats = [f"HP: {int(unit.health)}", f"DMG: {unit.damage}", f"Player: {unit.player}"]
        for s in stats:
            txt = self.font_side.render(s, True, (200, 200, 200))
            surface.blit(txt, (win_w - sb_w + padding, y_offset))
            y_offset += 30
        
        y_offset += 20
        # Wrap Description
        words = unit.ability_desc.split(' ')
        line = ""
        for word in words:
            test_line = line + word + " "
            if self.font_desc.size(test_line)[0] < (sb_w - padding * 2):
                line = test_line
            else:
                surface.blit(self.font_desc.render(line, True, (255, 255, 255)), (win_w - sb_w + padding, y_offset))
                y_offset += 25
                line = word + " "
        surface.blit(self.font_desc.render(line, True, (255, 255, 255)), (win_w - sb_w + padding, y_offset))

    def draw_win_screen(self, surface, winner, win_w, win_h):
        overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        surface.blit(overlay, (0, 0))
        msg = self.font_main.render(f"PLAYER {winner} WINS!", True, (255, 255, 255))
        surface.blit(msg, (win_w // 2 - msg.get_width() // 2, win_h // 2))