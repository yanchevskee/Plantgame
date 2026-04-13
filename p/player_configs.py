import csv
from subclasses import Melon, Corn, Coconut, Garlic, Pepper, Potato, Pineapple, Lemon

def load_units_from_setup(filename="setup.tsv"):
    """
    Parses a TSV file to populate the board with unit instances.
    Assumes an 11-column board where index 5 is the center divider.
    """
    unit_types = {
        'Melon': Melon, 'Corn': Corn, 'Coconut': Coconut, 'Garlic': Garlic,
        'Pepper': Pepper, 'Potato': Potato, 'Pineapple': Pineapple, 'Lemon': Lemon
    }
    
    units = []
    try:
        with open(filename, 'r') as f:
            reader = csv.reader(f, delimiter='\t')
            for y, row in enumerate(reader):
                for x, cell in enumerate(row):
                    name = cell.strip()
                    # Check if the cell contains a valid unit name (case-insensitive)
                    match = next((key for key in unit_types if key.lower() == name.lower()), None)
                    
                    if match:
                        # Logic: Left half (0-4) is Player 1, Right half (6-10) is Player 2
                        # Column 5 is treated as the neutral divider
                        player = 1 if x < 5 else 2
                        units.append(unit_types[match](x, y, player))
    except FileNotFoundError:
        print(f"Error: {filename} not found. Returning empty unit list.")
        
    return units