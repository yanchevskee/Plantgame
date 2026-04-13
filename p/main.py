import pygame
import random
from subclasses import *
from board_renderer import BoardRenderer
from ui_renderer import UIRenderer
from player_configs import *
from ai import AIPlayer

import sys
import os

# States
MENU = 0
GAME = 1



def resource_path(relative_path):
    try:
    # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def get_legal_attacks(attacker, all_units):
    """Filters attack zones based on Garlic and Melon rules."""
    raw_zones = attacker.get_attack_zones(all_units)
    legal_zones = []

    # 1. Garlic Filter: Cannot attack Garlic if standing right next to it
    for zone in raw_zones:
        is_blocked_by_garlic = False
        for (tx, ty) in zone:
            target = next((u for u in all_units if u.grid_x == tx and u.grid_y == ty), None)
            if target and isinstance(target, Garlic) and target.player != attacker.player:
                # Check adjacency (1 tile in any direction including diagonals)
                if abs(attacker.grid_x - target.grid_x) <= 1 and abs(attacker.grid_y - target.grid_y) <= 1:
                    is_blocked_by_garlic = True
                    break
        if not is_blocked_by_garlic:
            legal_zones.append(zone)

    # 2. Melon Filter: If you CAN hit an enemy Melon, you MUST hit an enemy Melon
    enemy_melons = [u for u in all_units if isinstance(u, Melon) and u.player != attacker.player]
    zones_hitting_melon = []
    
    for zone in legal_zones:
        hits_melon = any(any(m.grid_x == tx and m.grid_y == ty for m in enemy_melons) for tx, ty in zone)
        if hits_melon:
            zones_hitting_melon.append(zone)

    # If at least one legal attack hits a melon, player is restricted to those attacks
    if zones_hitting_melon:
        return zones_hitting_melon
    
    return legal_zones

def main():
    pygame.init()
    screen = pygame.display.set_mode((1150, 950), pygame.RESIZABLE)
    clock = pygame.time.Clock()
    
    ai = AIPlayer(2)

    state = MENU
    vs_computer = False
    ai_timer = 0 # To prevent AI from moving instantly


    board = BoardRenderer()
    ui = UIRenderer()

    unit_ord = []

    #units = [Corn(x + offset, y + offset, p) for p, offset in [(1, 1), (2, 7)] for x in range(3) for y in range(3)]
    units = load_units_from_setup()

    grid_data = [[random.randint(0, 1) for _ in range(11)] for _ in range(11)]
    
    current_turn, selected_unit, winner = 1, None, None

    while True:
        dt = clock.tick(60) / 1000.0
        win_w, win_h = screen.get_size()

        if state == MENU:
            screen.fill((30, 30, 35))
            # Titles
            title_font = pygame.font.SysFont("Arial", 80, bold=True)
            sub_font = pygame.font.SysFont("Arial", 30)
            
            t_surf = title_font.render("Flora at Fray", True, (255, 255, 255))
            s_surf = sub_font.render("game by Alek J", True, (150, 150, 150))
            screen.blit(t_surf, (win_w//2 - t_surf.get_width()//2, 150))
            screen.blit(s_surf, (win_w//2 - s_surf.get_width()//2, 240))

            # Buttons
            btn_hot = pygame.Rect(win_w//2 - 150, 400, 300, 60)
            btn_cpu = pygame.Rect(win_w//2 - 150, 480, 300, 60)
            
            for btn, txt in [(btn_hot, "Hotseat"), (btn_cpu, "VS Computer")]:
                pygame.draw.rect(screen, (60, 60, 70), btn, border_radius=10)
                bt_surf = sub_font.render(txt, True, (255, 255, 255))
                screen.blit(bt_surf, (btn.centerx - bt_surf.get_width()//2, btn.centery - bt_surf.get_height()//2))

            for event in pygame.event.get():
                if event.type == pygame.QUIT: return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_hot.collidepoint(event.pos):
                        vs_computer = False
                        state = GAME
                    if btn_cpu.collidepoint(event.pos):
                        vs_computer = True
                        state = GAME
            pygame.display.flip()
            continue





        board_area_w = win_w - 250
        ts = int((min(board_area_w, win_h - 80) * 0.9) // 11)
        ox, oy = (board_area_w - ts*11)//2, 80 + (win_h - 80 - ts*11)//2
        
        mx, my = pygame.mouse.get_pos()
        hx, hy = (mx - ox)//ts, (my - oy)//ts

        units = [u for u in units if u.health > 0]
        for u in units: u.update(dt)


        # AI Turn Logic
        if not winner and vs_computer and current_turn == 2:
            ai_timer += dt
            if ai_timer > 1.0: # 1 second delay so user can see what's happening
                move = ai.compute_move(units, get_legal_attacks)
                if move:
                    u = move["unit"]
                    tx, ty = move["target_pos"]
                    if move["type"] == "move":
                        u.start_move(tx, ty, ts, ox, oy)
                    else:
                        # Find the zone that includes the target pos
                        zones = get_legal_attacks(u, units)
                        target_zone = next((z for z in zones if (tx, ty) in z), [])
                        for zx, zy in target_zone:
                            target = next((tu for tu in units if tu.grid_x==zx and tu.grid_y==zy), None)
                            if target: target.health -= u.damage
                    current_turn = 1
                else: # No moves possible, skip turn
                    current_turn = 1
                ai_timer = 0

        if not winner:
            p1_units = [u for u in units if u.player == 1]
            p2_units = [u for u in units if u.player == 2]
            if not p1_units: winner = 2
            elif not p2_units: winner = 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT: return
            if event.type == pygame.MOUSEBUTTONDOWN and not winner:
                if 0 <= hx < 11 and 0 <= hy < 11:
                    clicked = next((u for u in units if u.grid_x == hx and u.grid_y == hy), None)
                    if clicked == selected_unit and clicked is not None: 
                        selected_unit = None
                    elif clicked and clicked.player == current_turn: 
                        selected_unit = clicked
                    elif selected_unit:
                        moves = selected_unit.get_valid_moves(units)
                        # Use the new filtered legal attacks
                        atks = get_legal_attacks(selected_unit, units)
                        target_zone = next((z for z in atks if (hx, hy) in z), None)

                        if (hx, hy) in moves:
                            selected_unit.start_move(hx, hy, ts, ox, oy)
                            current_turn, selected_unit = 3 - current_turn, None
                        elif target_zone:
                            for tx, ty in target_zone:
                                target = next((u for u in units if u.grid_x==tx and u.grid_y==ty), None)
                                if target: target.health -= selected_unit.damage
                            current_turn, selected_unit = 3 - current_turn, None

        board.render(screen, grid_data, ts, ox, oy)
        ui.draw_turn_bar(screen, current_turn, board_area_w)
        ui.draw_sidebar(screen, selected_unit, win_w, win_h)

        if selected_unit and not selected_unit.is_moving:
            # Render Movement
            for tx, ty in selected_unit.get_valid_moves(units):
                alpha = 180 if (hx==tx and hy==ty) else 80
                s = pygame.Surface((ts, ts), pygame.SRCALPHA)
                s.fill((255, 255, 255, alpha))
                screen.blit(s, (ox + tx*ts, oy + ty*ts))

            # Render Filtered Attack Highlights
            legal_atks = get_legal_attacks(selected_unit, units)
            for zone in legal_atks:
                is_hov = (hx, hy) in zone
                for tx, ty in zone:
                    t_u = next((u for u in units if u.grid_x==tx and u.grid_y==ty), None)
                    if t_u:
                        alpha = 220 if is_hov else 120
                        # Show red for enemies, blue/purple for ally collateral
                        color = (255, 40, 40, alpha) if t_u.player != selected_unit.player else (200, 0, 255, alpha//2)
                        s = pygame.Surface((ts, ts), pygame.SRCALPHA)
                        s.fill(color)
                        screen.blit(s, (ox + tx*ts, oy + ty*ts))

        for u in units: u.draw(screen, ts, ox, oy)
        if winner: ui.draw_win_screen(screen, winner, win_w, win_h)
        pygame.display.flip()

if __name__ == "__main__":
    main()