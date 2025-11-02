import pickle
import json
import pprint
from map_utils import get_bounds, build_full_array

def save_maps(layout_map, collision_map, npc_map, decorations_map):
    bounds = get_bounds(layout_map, collision_map, npc_map, decorations_map)
    layout_array = build_full_array(layout_map, bounds)
    collision_array = build_full_array(collision_map, bounds)
    npc_array = build_full_array(npc_map, bounds)
    decoration_array = build_full_array(decorations_map, bounds)
    try:
        with open("layout_map.txt", "w") as f:
            f.write("MAP_LAYOUT = [\n")
            for row in layout_array:
                f.write("    " + str(row) + ",\n")
            f.write("]\n")
        with open("collision_map.txt", "w") as f:
            f.write("MAP_COLLISION = [\n")
            for row in collision_array:
                f.write("    " + str(row) + ",\n")
            f.write("]\n")
        with open("npc_map.txt", "w") as f:
            f.write("MAP_NPC = " + pprint.pformat(npc_map, indent=4) + "\n")
        with open("decoration_map.txt", "w") as f:
            f.write("MAP_DECORATIONS = [\n")
            for row in decoration_array:
                f.write("    " + str(row) + ",\n")
            f.write("]\n")
        print("Export: Warstwy zapisane pomyślnie.")
    except Exception as e:
        print("Error saving maps:", e)

def auto_save_project(layout_map, collision_map, npc_map, decorations_map):
    try:
        with open("project_autosave.mapproj", "wb") as f:
            data = {
                "layout": layout_map,
                "collision": collision_map,
                "npc": npc_map,
                "decoration": decorations_map
            }
            pickle.dump(data, f)
        print("Autosave: Projekt zapisany pomyślnie.")
    except Exception as e:
        print("Error autosaving project:", e)

def export_project_txt(layout_map, collision_map, npc_map, decorations_map, filename, center_marker=None):
    """
    Eksportuje projekt do pliku TXT (np. map.py) w zadanym formacie.
    W MAP_LAYOUT, jeśli komórka odpowiada center_marker, wartość jest zapisywana jako np. "3 center".
    """
    bounds = get_bounds(layout_map, collision_map, npc_map, decorations_map)
    min_col, max_col, min_row, max_row = bounds

    layout_dict = {}
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            value = layout_map.get((col, row), 0)
            if center_marker is not None and (col, row) == center_marker:
                value = f"{value} center"
            layout_dict[(col, row)] = value

    collision_dict = {}
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            collision_dict[(col, row)] = collision_map.get((col, row), 0)

    decoration_dict = {}
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            decoration_dict[(col, row)] = decorations_map.get((col, row), 0)

    npc_dict = npc_map 

    output = "# map.py\n\n"
    output += "# MAP_LAYOUT – przykładowy układ płytek (1-indeksowany).\n"
    output += "# Możesz dodać dopisek \"center\" do komórki, np. \"5 center\", aby oznaczyć punkt odniesienia.\n"
    output += "MAP_LAYOUT = " + format_dict(layout_dict) + "\n\n"
    output += "# MAP_COLLISION – przykładowy układ kolizji (0 – brak, 1 – kolizja)\n"
    output += "MAP_COLLISION = " + format_dict(collision_dict) + "\n\n"
    output += "# MAP_DECORATIONS – przykładowy układ dekoracji (0 – brak, wartości >=1 oznaczają ID dekoracji)\n"
    output += "MAP_DECORATIONS = " + format_dict(decoration_dict) + "\n\n"
    output += "# MAP_NPC – przykładowy układ pozycji NPC (klucze: (kolumna, wiersz), wartości: ID NPC)\n"
    output += "MAP_NPC = " + format_dict(npc_dict) + "\n"

    try:
        with open(filename, "w") as f:
            f.write(output)
        print("Export (TXT) saved as", filename)
    except Exception as e:
        print("Error exporting project (TXT):", e)

def export_project_human(layout_map, collision_map, npc_map, decorations_map, filename):
    """
    Eksportuje projekt do pliku JSON (czytelnego dla człowieka),
    gdzie dane warstw są zapisywane jako macierze według wspólnego bounding boxu.
    """
    bounds = get_bounds(layout_map, collision_map, npc_map, decorations_map)
    data = {
        "layout": build_full_array(layout_map, bounds),
        "collision": build_full_array(collision_map, bounds),
        "npc": build_full_array(npc_map, bounds),
        "decoration": build_full_array(decorations_map, bounds)
    }
    try:
        with open(filename, "w") as f:
            json.dump(data, f, indent=4)
        print("Export (human-readable) saved as", filename)
    except Exception as e:
        print("Error exporting project (human-readable):", e)

def format_dict(d):
    """Formatuje słownik jako string w stylu: { (0, 0): 1, (1, 0): 1, ... }"""
    items = []
    for key in sorted(d.keys()):
        value = d[key]
        items.append(f"{key}: {value!r}")
    return "{ " + ", ".join(items) + " }"
