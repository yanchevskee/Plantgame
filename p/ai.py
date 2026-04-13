import random
import math

class AIPlayer:
    def __init__(self, player_num, depth=2):
        self.player_num = player_num
        # Depth 3 means the AI simulates: AI Move -> Player Counter -> AI Follow-up
        self.depth = depth 

    def compute_move(self, units, get_legal_attacks_func):
        best_move = None
        best_val = -math.inf
        alpha = -math.inf
        beta = math.inf

        alive_units = [u for u in units if u.health > 0]
        if not any(u.player == self.player_num for u in alive_units):
            return None

        # 1. Get all possible actions for the AI
        actions = self.get_all_actions(self.player_num, alive_units, get_legal_attacks_func)
        if not actions:
            return None

        # Sort actions: evaluate attacks first. This drastically speeds up Alpha-Beta pruning.
        actions.sort(key=lambda a: (0 if a['type'] == 'attack' else 1, random.random()))

        for action in actions:
            # Simulate the action on the real units
            undo_data = self.simulate_action(action, units)
            
            # Recursively call Minimax to see how the player will respond
            val = self.minimax(units, self.depth - 1, alpha, beta, False, get_legal_attacks_func)
            
            # Revert the simulation
            self.undo_action(action, undo_data)

            # Add a tiny amount of noise so the AI doesn't repeat identical paths infinitely on ties
            val += random.uniform(-0.1, 0.1)

            if val > best_val:
                best_val = val
                best_move = action
            
            alpha = max(alpha, best_val)

        return best_move

    def minimax(self, units, depth, alpha, beta, is_maximizing, get_legal_attacks_func):
        # We constantly filter for units that are actually alive in this current simulated timeline
        alive_units = [u for u in units if u.health > 0]
        my_units = [u for u in alive_units if u.player == self.player_num]
        enemy_units = [u for u in alive_units if u.player != self.player_num]

        # Terminal conditions: Game over, or we hit our depth limit
        if not my_units: return -999999
        if not enemy_units: return 999999
        if depth == 0:
            return self.evaluate_board(alive_units)

        current_player = self.player_num if is_maximizing else (3 - self.player_num)
        actions = self.get_all_actions(current_player, alive_units, get_legal_attacks_func)

        # If a player is completely stuck, skip their turn
        if not actions:
            return self.minimax(units, depth - 1, alpha, beta, not is_maximizing, get_legal_attacks_func)

        actions.sort(key=lambda a: (0 if a['type'] == 'attack' else 1, random.random()))

        if is_maximizing:
            max_eval = -math.inf
            for action in actions:
                undo_data = self.simulate_action(action, units)
                ev = self.minimax(units, depth - 1, alpha, beta, False, get_legal_attacks_func)
                self.undo_action(action, undo_data)
                max_eval = max(max_eval, ev)
                alpha = max(alpha, ev)
                if beta <= alpha: break # Alpha-Beta Cutoff
            return max_eval
        else:
            min_eval = math.inf
            for action in actions:
                undo_data = self.simulate_action(action, units)
                ev = self.minimax(units, depth - 1, alpha, beta, True, get_legal_attacks_func)
                self.undo_action(action, undo_data)
                min_eval = min(min_eval, ev)
                beta = min(beta, ev)
                if beta <= alpha: break # Alpha-Beta Cutoff
            return min_eval

    def get_all_actions(self, player_num, alive_units, get_legal_attacks_func):
        actions = []
        team_units = [u for u in alive_units if u.player == player_num]
        
        for u in team_units:
            # Gather valid attacks
            legal_zones = get_legal_attacks_func(u, alive_units)
            for zone in legal_zones:
                if zone:
                    actions.append({
                        'type': 'attack',
                        'unit': u,
                        'target_pos': zone[0],
                        'zone': zone
                    })
            
            # Gather valid movements
            moves = u.get_valid_moves(alive_units)
            for mx, my in moves:
                actions.append({
                    'type': 'move',
                    'unit': u,
                    'target_pos': (mx, my)
                })
        return actions

    def simulate_action(self, action, units):
        """Applies the action to the real unit objects and returns data to revert it."""
        undo_data = {}
        if action['type'] == 'move':
            u = action['unit']
            undo_data['unit'] = u
            undo_data['old_pos'] = (u.grid_x, u.grid_y)
            u.grid_x, u.grid_y = action['target_pos']
        elif action['type'] == 'attack':
            u = action['unit']
            damage = u.damage
            undo_data['healths'] = {}
            for tx, ty in action['zone']:
                # Find the alive unit occupying the targeted blast tile
                target = next((t for t in units if t.grid_x == tx and t.grid_y == ty and t.health > 0), None)
                if target:
                    undo_data['healths'][target] = target.health
                    target.health -= damage
        return undo_data

    def undo_action(self, action, undo_data):
        """Uses the undo_data to restore units exactly as they were."""
        if action['type'] == 'move':
            u = undo_data['unit']
            u.grid_x, u.grid_y = undo_data['old_pos']
        elif action['type'] == 'attack':
            for target, old_hp in undo_data['healths'].items():
                target.health = old_hp # This brings "dead" units back to life perfectly

    def evaluate_board(self, alive_units):
        """
        The core of the AI's logic. By evaluating the material strictly, 
        Minimax naturally avoids danger (as danger = simulated health loss).
        """
        score = 0
        my_units = [u for u in alive_units if u.player == self.player_num]
        enemy_units = [u for u in alive_units if u.player != self.player_num]

        for u in alive_units:
            is_me = (u.player == self.player_num)
            sign = 1 if is_me else -1
            
            # Material Worth
            base_val = 1000
            hp_val = u.health * 100
            dmg_val = u.damage * 200
            
            # High Damage units (>= 3) are strictly protected and heavily targeted
            is_heavy = u.damage >= 3
            multiplier = 2.5 if is_heavy else 1.0
            
            unit_score = (base_val + hp_val + dmg_val) * multiplier
            score += sign * unit_score

            # Positional Worth: Force units to continually push forward
            target_list = enemy_units if is_me else my_units
            if target_list:
                closest_dist = min(abs(u.grid_x - t.grid_x) + abs(u.grid_y - t.grid_y) for t in target_list)
                pos_bonus = (25 - closest_dist) * 10
                
                # Push offensive units further forward 
                # (Minimax will naturally veto this bonus if the tile is inside the enemy's attack range!)
                if is_heavy:
                    pos_bonus *= 2
                
                score += sign * pos_bonus
                
        return score