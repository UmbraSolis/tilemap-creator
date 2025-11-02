from config import TILE_SIZE

def build_array(map_dict):
    """
    Buduje macierz (listę list) na podstawie słownika warstwy.
    Jeśli warstwa jest pusta, zwraca pustą listę.
    """
    keys = set(map_dict.keys())
    if not keys:
        return []
    min_col = min(k[0] for k in keys)
    max_col = max(k[0] for k in keys)
    min_row = min(k[1] for k in keys)
    max_row = max(k[1] for k in keys)
    array = []
    for row in range(min_row, max_row + 1):
        current_row = [map_dict.get((col, row), 0) for col in range(min_col, max_col + 1)]
        array.append(current_row)
    return array

def get_bounds(layout_map, collision_map, npc_map, decorations_map):
    """
    Ustala globalny bounding box na podstawie warstwy layout (jeśli niepusta)
    lub łącznej unii kluczy pozostałych warstw.
    Zwraca (min_col, max_col, min_row, max_row).
    """
    if layout_map:
        keys = set(layout_map.keys())
    else:
        keys = set()
        for d in (collision_map, npc_map, decorations_map):
            keys.update(d.keys())
    if not keys:
        return (0, 0, 0, 0)
    min_col = min(k[0] for k in keys)
    max_col = max(k[0] for k in keys)
    min_row = min(k[1] for k in keys)
    max_row = max(k[1] for k in keys)
    return (min_col, max_col, min_row, max_row)

def build_full_array(map_dict, bounds):
    """Buduje macierz dla danej warstwy według ustalonego bounding boxu."""
    min_col, max_col, min_row, max_row = bounds
    array = []
    for row in range(min_row, max_row + 1):
        current_row = [map_dict.get((col, row), 0) for col in range(min_col, max_col + 1)]
        array.append(current_row)
    return array
