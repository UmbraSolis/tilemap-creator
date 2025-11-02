import pygame
import sys
import pickle
import json
from config import *
from assets import load_tiles, load_decorations
from map_utils import get_bounds, build_full_array
from file_io import save_maps, auto_save_project, export_project_txt, export_project_human
from ui import update_buttons_rects

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Tilemap Editor")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 16)

    # Ładowanie zasobów
    tile_animations = load_tiles()
    decoration_animations = load_decorations()

    current_tile = 1         
    current_decoration = 1  

    # Warstwy
    layout_map = {}
    collision_map = {}
    npc_map = {}
    decorations_map = {}

    mode = MODE_LAYOUT
    current_npc_id = 1
    npc_id_input = str(current_npc_id)
    npc_input_active = False

    # Widoczność warstw
    show_layout = True
    show_collision = True
    show_npc = True
    show_decorations = True

    cam_x = 0
    cam_y = 0
    zoom = 1.0

    last_autosave_time = pygame.time.get_ticks()

    npc_input_rect = pygame.Rect(MAP_AREA_WIDTH + 10, WINDOW_HEIGHT - 260, 100, 24)

    panning = False
    pan_start_x = 0
    pan_start_y = 0
    cam_x0 = 0
    cam_y0 = 0

    # Zmienne dla zaznaczania obszaru
    is_selecting = False
    select_start = None   
    select_end = None    
    select_mode = None    

    # Center marker
    center_marker = None

    # Definicja przycisków
    buttons_def = [
        {"label": "Save Proj", "action": None},
        {"label": "Open Proj", "action": None},
        {"label": "Export TXT", "action": None},
        {"label": "Exp Hum", "action": None},
        {"label": "Open Lay", "action": None},
        {"label": "Open Coll", "action": None},
        {"label": "Open NPC", "action": None},
        {"label": "Open Dec", "action": None},
        {"label": "Mode Lay", "action": None},
        {"label": "Mode Coll", "action": None},
        {"label": "Mode NPC", "action": None},
        {"label": "Mode Dec", "action": None},
        {"label": "Tog Lay", "action": None},
        {"label": "Tog Coll", "action": None},
        {"label": "Tog NPC", "action": None},
        {"label": "Tog Dec", "action": None}
    ]
    button_width = 140
    button_height = 24
    gap_x = 10
    gap_y = 4
    base_y = 300
    update_buttons_rects(buttons_def, base_y, button_width, button_height, gap_x, gap_y)

    def button_save_project():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.asksaveasfilename(
            title="Save Project",
            defaultextension=".mapproj",
            filetypes=[("Map Project Files", "*.mapproj")]
        )
        root.destroy()
        if filename:
            data = {"layout": layout_map, "collision": collision_map, "npc": npc_map, "decoration": decorations_map}
            with open(filename, "wb") as f:
                pickle.dump(data, f)
            print("Project saved as", filename)

    def button_open_project():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.askopenfilename(
            title="Open Project",
            defaultextension=".mapproj",
            filetypes=[("Map Project Files", "*.mapproj")]
        )
        root.destroy()
        if filename:
            with open(filename, "rb") as f:
                data = pickle.load(f)
            nonlocal layout_map, collision_map, npc_map, decorations_map
            layout_map = data.get("layout", {})
            collision_map = data.get("collision", {})
            npc_map = data.get("npc", {})
            decorations_map = data.get("decoration", {})
            print("Project loaded:", filename)

    def button_export_txt():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.asksaveasfilename(
            title="Export Project (TXT)",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )
        root.destroy()
        if filename:
            from file_io import export_project_txt
            export_project_txt(layout_map, collision_map, npc_map, decorations_map, filename, center_marker)

    def button_export_human():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.asksaveasfilename(
            title="Export Human-Readable",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        root.destroy()
        if filename:
            bounds = get_bounds(layout_map, collision_map, npc_map, decorations_map)
            data = {
                "layout": build_full_array(layout_map, bounds),
                "collision": build_full_array(collision_map, bounds),
                "npc": build_full_array(npc_map, bounds),
                "decoration": build_full_array(decorations_map, bounds)
            }
            with open(filename, "w") as f:
                json.dump(data, f, indent=4)
            print("Human-readable export saved as", filename)

    def button_open_layout():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.askopenfilename(title="Open Layout", filetypes=[("Text files", "*.txt")])
        root.destroy()
        if filename:
            with open(filename, "r") as f:
                content = f.read()
            try:
                layout_data = eval(content.split("=", 1)[1])
                layout_map.clear()
                for r, row in enumerate(layout_data):
                    for c, value in enumerate(row):
                        if value != 0:
                            layout_map[(c, r)] = value
            except Exception as e:
                print("Error loading layout:", e)

    def button_open_collision():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.askopenfilename(title="Open Collision", filetypes=[("Text files", "*.txt")])
        root.destroy()
        if filename:
            with open(filename, "r") as f:
                content = f.read()
            try:
                collision_data = eval(content.split("=", 1)[1])
                collision_map.clear()
                for r, row in enumerate(collision_data):
                    for c, value in enumerate(row):
                        if value != 0:
                            collision_map[(c, r)] = value
            except Exception as e:
                print("Error loading collision:", e)

    def button_open_npc():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.askopenfilename(title="Open NPC", filetypes=[("Text files", "*.txt")])
        root.destroy()
        if filename:
            with open(filename, "r") as f:
                content = f.read()
            try:
                npc_data = eval(content.split("=", 1)[1])
                npc_map.clear()
                for r, row in enumerate(npc_data):
                    for c, value in enumerate(row):
                        if value != 0:
                            npc_map[(c, r)] = value
            except Exception as e:
                print("Error loading NPC:", e)

    def button_open_decoration():
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        filename = filedialog.askopenfilename(title="Open Decoration", filetypes=[("Text files", "*.txt")])
        root.destroy()
        if filename:
            with open(filename, "r") as f:
                content = f.read()
            try:
                decoration_data = eval(content.split("=", 1)[1])
                decorations_map.clear()
                for r, row in enumerate(decoration_data):
                    for c, value in enumerate(row):
                        if value != 0:
                            decorations_map[(c, r)] = value
            except Exception as e:
                print("Error loading decoration:", e)

    def button_set_mode_layout():
        nonlocal mode
        mode = MODE_LAYOUT

    def button_set_mode_collision():
        nonlocal mode
        mode = MODE_COLLISION

    def button_set_mode_npc():
        nonlocal mode
        mode = MODE_NPC

    def button_set_mode_decoration():
        nonlocal mode
        mode = MODE_DECORATION

    def button_toggle_layout_visibility():
        nonlocal show_layout
        show_layout = not show_layout

    def button_toggle_collision_visibility():
        nonlocal show_collision
        show_collision = not show_collision

    def button_toggle_npc_visibility():
        nonlocal show_npc
        show_npc = not show_npc

    def button_toggle_decoration_visibility():
        nonlocal show_decorations
        show_decorations = not show_decorations

    buttons_def[0]["action"] = button_save_project
    buttons_def[1]["action"] = button_open_project
    buttons_def[2]["action"] = button_export_txt
    buttons_def[3]["action"] = button_export_human
    buttons_def[4]["action"] = button_open_layout
    buttons_def[5]["action"] = button_open_collision
    buttons_def[6]["action"] = button_open_npc
    buttons_def[7]["action"] = button_open_decoration
    buttons_def[8]["action"] = button_set_mode_layout
    buttons_def[9]["action"] = button_set_mode_collision
    buttons_def[10]["action"] = button_set_mode_npc
    buttons_def[11]["action"] = button_set_mode_decoration
    buttons_def[12]["action"] = button_toggle_layout_visibility
    buttons_def[13]["action"] = button_toggle_collision_visibility
    buttons_def[14]["action"] = button_toggle_npc_visibility
    buttons_def[15]["action"] = button_toggle_decoration_visibility
    update_buttons_rects(buttons_def, base_y, button_width, button_height, gap_x, gap_y)

    def fill_selection(start, end, sel_mode):
        s_col = min(start[0], end[0])
        e_col = max(start[0], end[0])
        s_row = min(start[1], end[1])
        e_row = max(start[1], end[1])
        for row in range(s_row, e_row + 1):
            for col in range(s_col, e_col + 1):
                if mode == MODE_LAYOUT:
                    if sel_mode == "draw":
                        layout_map[(col, row)] = current_tile
                    else:
                        layout_map.pop((col, row), None)
                elif mode == MODE_COLLISION:
                    if sel_mode == "draw":
                        collision_map[(col, row)] = 1
                    else:
                        collision_map.pop((col, row), None)
                elif mode == MODE_NPC:
                    if sel_mode == "draw":
                        npc_map[(col, row)] = current_npc_id
                    else:
                        npc_map.pop((col, row), None)
                elif mode == MODE_DECORATION:
                    if sel_mode == "draw":
                        decorations_map[(col, row)] = current_decoration
                    else:
                        decorations_map.pop((col, row), None)

    try:
        while True:
            current_time = pygame.time.get_ticks()
            if current_time - last_autosave_time >= AUTOSAVE_INTERVAL:
                auto_save_project(layout_map, collision_map, npc_map, decorations_map)
                last_autosave_time = current_time

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.KEYDOWN:
                    if npc_input_active:
                        if event.key == pygame.K_RETURN:
                            try:
                                current_npc_id = int(npc_id_input)
                            except:
                                current_npc_id = 1
                            npc_input_active = False
                        elif event.key == pygame.K_BACKSPACE:
                            npc_id_input = npc_id_input[:-1]
                        elif event.unicode.isdigit():
                            npc_id_input += event.unicode
                        continue

                    if event.key == pygame.K_s:
                        button_save_project()
                    elif event.key == pygame.K_q:
                        button_open_project()
                    elif event.key == pygame.K_o:
                        button_open_layout()
                    elif event.key == pygame.K_p:
                        button_open_collision()
                    elif event.key == pygame.K_n:
                        button_open_npc()
                    elif event.key == pygame.K_d:
                        button_set_mode_decoration()
                    elif event.key == pygame.K_l:
                        button_set_mode_layout()
                    elif event.key == pygame.K_c:
                        button_set_mode_collision()
                    elif event.key == pygame.K_m:
                        button_set_mode_npc()
                    elif event.key == pygame.K_F1:
                        button_toggle_layout_visibility()
                    elif event.key == pygame.K_F2:
                        button_toggle_collision_visibility()
                    elif event.key == pygame.K_F3:
                        button_toggle_npc_visibility()
                    elif event.key == pygame.K_F4:
                        button_toggle_decoration_visibility()
                    elif event.key == pygame.K_e:
                        button_export_txt()
                    elif event.key == pygame.K_r:
                        button_export_human()
                    elif event.key == pygame.K_z:
                        # Center marker przy naciśnięciu Z
                        mx, my = pygame.mouse.get_pos()
                        if mx < MAP_AREA_WIDTH:
                            world_x = mx / zoom + cam_x
                            world_y = my / zoom + cam_y
                            col = int(world_x // TILE_SIZE)
                            row = int(world_y // TILE_SIZE)
                            center_marker = (col, row)
                            print("Center marker set at", center_marker)
                    elif event.key == pygame.K_LEFT:
                        cam_x -= SCROLL_SPEED / zoom
                    elif event.key == pygame.K_RIGHT:
                        cam_x += SCROLL_SPEED / zoom
                    elif event.key == pygame.K_UP:
                        cam_y -= SCROLL_SPEED / zoom
                    elif event.key == pygame.K_DOWN:
                        cam_y += SCROLL_SPEED / zoom

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    # Zaznaczenie z shift
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        is_selecting = True
                        world_x = mouse_x / zoom + cam_x
                        world_y = mouse_y / zoom + cam_y
                        col = int(world_x // TILE_SIZE)
                        row = int(world_y // TILE_SIZE)
                        select_start = (col, row)
                        if event.button == 1:
                            select_mode = "draw"
                        elif event.button == 3:
                            select_mode = "delete"
                        continue

                    if event.button == 2:
                        panning = True
                        pan_start_x, pan_start_y = event.pos
                        cam_x0, cam_y0 = cam_x, cam_y
                        continue

                    if npc_input_rect.collidepoint(mouse_x, mouse_y):
                        npc_input_active = True
                        npc_id_input = ""
                        continue
                    else:
                        npc_input_active = False

                    if mouse_x >= MAP_AREA_WIDTH:
                        if event.button == 1:
                            for btn in buttons_def:
                                if btn["rect"].collidepoint(mouse_x, mouse_y):
                                    btn["action"]()
                                    break
                            else:
                                index = (mouse_y - 10) // (TILE_SIZE + 4)
                                if mode == MODE_DECORATION:
                                    if 0 <= index < len(decoration_animations):
                                        current_decoration = index + 1
                                else:
                                    if 0 <= index < len(tile_animations):
                                        current_tile = index + 1
                        continue

                    world_x = mouse_x / zoom + cam_x
                    world_y = mouse_y / zoom + cam_y
                    col = int(world_x // TILE_SIZE)
                    row = int(world_y // TILE_SIZE)
                    if event.button == 1:
                        if mode == MODE_LAYOUT:
                            layout_map[(col, row)] = current_tile
                        elif mode == MODE_COLLISION:
                            collision_map[(col, row)] = 1
                        elif mode == MODE_NPC:
                            npc_map[(col, row)] = current_npc_id
                        elif mode == MODE_DECORATION:
                            decorations_map[(col, row)] = current_decoration
                    elif event.button == 3:
                        if mode == MODE_LAYOUT:
                            layout_map.pop((col, row), None)
                        elif mode == MODE_COLLISION:
                            collision_map.pop((col, row), None)
                        elif mode == MODE_NPC:
                            npc_map.pop((col, row), None)
                        elif mode == MODE_DECORATION:
                            decorations_map.pop((col, row), None)

                elif event.type == pygame.MOUSEBUTTONUP:
                    if (pygame.key.get_mods() & pygame.KMOD_SHIFT) and is_selecting:
                        world_x = event.pos[0] / zoom + cam_x
                        world_y = event.pos[1] / zoom + cam_y
                        col = int(world_x // TILE_SIZE)
                        row = int(world_y // TILE_SIZE)
                        select_end = (col, row)
                        fill_selection(select_start, select_end, select_mode)
                        is_selecting = False
                        select_start = None
                        select_end = None
                        select_mode = None
                    elif event.button == 2:
                        panning = False

                elif event.type == pygame.MOUSEMOTION:
                    if panning:
                        dx = event.pos[0] - pan_start_x
                        dy = event.pos[1] - pan_start_y
                        cam_x = cam_x0 - dx / zoom
                        cam_y = cam_y0 - dy / zoom
                    if is_selecting:
                        world_x = event.pos[0] / zoom + cam_x
                        world_y = event.pos[1] / zoom + cam_y
                        col = int(world_x // TILE_SIZE)
                        row = int(world_y // TILE_SIZE)
                        select_end = (col, row)
                    else:
                        if pygame.mouse.get_pressed()[0]:
                            mx, my = event.pos
                            if mx < MAP_AREA_WIDTH:
                                world_x = mx / zoom + cam_x
                                world_y = my / zoom + cam_y
                                col = int(world_x // TILE_SIZE)
                                row = int(world_y // TILE_SIZE)
                                if mode == MODE_LAYOUT:
                                    layout_map[(col, row)] = current_tile
                                elif mode == MODE_COLLISION:
                                    collision_map[(col, row)] = 1
                                elif mode == MODE_NPC:
                                    npc_map[(col, row)] = current_npc_id
                                elif mode == MODE_DECORATION:
                                    decorations_map[(col, row)] = current_decoration

                elif event.type == pygame.MOUSEWHEEL:
                    mx, my = pygame.mouse.get_pos()
                    world_x = mx / zoom + cam_x
                    world_y = my / zoom + cam_y
                    new_zoom = zoom * (1 + ZOOM_STEP * event.y)
                    new_zoom = max(ZOOM_MIN, min(new_zoom, ZOOM_MAX))
                    zoom = new_zoom
                    cam_x = world_x - mx / zoom
                    cam_y = world_y - my / zoom

            # Rysowanie
            screen.fill(BG_COLOR)
            tile_screen_size = int(TILE_SIZE * zoom)
            visible_cols = int(MAP_AREA_WIDTH / tile_screen_size) + 2
            visible_rows = int(WINDOW_HEIGHT / tile_screen_size) + 2
            start_col = int(cam_x // TILE_SIZE)
            start_row = int(cam_y // TILE_SIZE)
            current_time = pygame.time.get_ticks()

            if show_layout:
                for row in range(start_row, start_row + visible_rows):
                    for col in range(start_col, start_col + visible_cols):
                        sx = int((col * TILE_SIZE - cam_x) * zoom)
                        sy = int((row * TILE_SIZE - cam_y) * zoom)
                        tile_id = layout_map.get((col, row), 0)
                        if tile_id != 0 and tile_id - 1 < len(tile_animations):
                            anim = tile_animations[tile_id - 1]
                            fi = (current_time // ANIM_FRAME_DURATION) % len(anim)
                            img = anim[fi]
                            if zoom != 1.0:
                                img = pygame.transform.scale(img, (tile_screen_size, tile_screen_size))
                            screen.blit(img, (sx, sy))
            
            if show_decorations:
                for row in range(start_row, start_row + visible_rows):
                    for col in range(start_col, start_col + visible_cols):
                        sx = int((col * TILE_SIZE - cam_x) * zoom)
                        sy = int((row * TILE_SIZE - cam_y) * zoom)
                        deco_id = decorations_map.get((col, row), 0)
                        if deco_id != 0 and deco_id - 1 < len(decoration_animations):
                            anim = decoration_animations[deco_id - 1]
                            fi = (current_time // ANIM_FRAME_DURATION) % len(anim)
                            img = anim[fi]
                            if zoom != 1.0:
                                img = pygame.transform.scale(img, (tile_screen_size, tile_screen_size))
                            screen.blit(img, (sx, sy))
            
            if show_collision:
                for row in range(start_row, start_row + visible_rows):
                    for col in range(start_col, start_col + visible_cols):
                        sx = int((col * TILE_SIZE - cam_x) * zoom)
                        sy = int((row * TILE_SIZE - cam_y) * zoom)
                        if collision_map.get((col, row), 0) == 1:
                            overlay = pygame.Surface((tile_screen_size, tile_screen_size), pygame.SRCALPHA)
                            overlay.fill((255, 0, 0, 128))
                            screen.blit(overlay, (sx, sy))
            
            if show_npc:
                for row in range(start_row, start_row + visible_rows):
                    for col in range(start_col, start_col + visible_cols):
                        if npc_map.get((col, row), 0) != 0:
                            sx = int((col * TILE_SIZE - cam_x) * zoom)
                            sy = int((row * TILE_SIZE - cam_y) * zoom)
                            overlay = pygame.Surface((tile_screen_size, tile_screen_size), pygame.SRCALPHA)
                            overlay.fill((0, 0, 255, 128))
                            screen.blit(overlay, (sx, sy))
                            npc_text = font.render(str(npc_map[(col, row)]), True, (255, 255, 255))
                            rect = npc_text.get_rect(center=(sx + tile_screen_size//2, sy + tile_screen_size//2))
                            screen.blit(npc_text, rect)
            
            grid = pygame.Surface((MAP_AREA_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            grid_color = (255, 255, 255, 64)
            world_left, world_top = cam_x, cam_y
            world_right = cam_x + MAP_AREA_WIDTH / zoom
            world_bottom = cam_y + WINDOW_HEIGHT / zoom
            first_v = int(world_left // TILE_SIZE) * TILE_SIZE
            if first_v < world_left:
                first_v += TILE_SIZE
            first_h = int(world_top // TILE_SIZE) * TILE_SIZE
            if first_h < world_top:
                first_h += TILE_SIZE
            for x in range(first_v, int(world_right) + TILE_SIZE, TILE_SIZE):
                sx = int((x - cam_x) * zoom)
                pygame.draw.line(grid, grid_color, (sx, 0), (sx, WINDOW_HEIGHT), 1)
            for y in range(first_h, int(world_bottom) + TILE_SIZE, TILE_SIZE):
                sy = int((y - cam_y) * zoom)
                pygame.draw.line(grid, grid_color, (0, sy), (MAP_AREA_WIDTH, sy), 1)
            screen.blit(grid, (0, 0))
            
            if is_selecting and select_start and select_end:
                s_col = min(select_start[0], select_end[0])
                e_col = max(select_start[0], select_end[0])
                s_row = min(select_start[1], select_end[1])
                e_row = max(select_start[1], select_end[1])
                rect_x = int((s_col * TILE_SIZE - cam_x) * zoom)
                rect_y = int((s_row * TILE_SIZE - cam_y) * zoom)
                rect_w = int(((e_col - s_col + 1) * TILE_SIZE) * zoom)
                rect_h = int(((e_row - s_row + 1) * TILE_SIZE) * zoom)
                sel_surface = pygame.Surface((rect_w, rect_h), pygame.SRCALPHA)
                sel_surface.fill((255, 255, 0, 80))
                screen.blit(sel_surface, (rect_x, rect_y))
                pygame.draw.rect(screen, HIGHLIGHT_COLOR, (rect_x, rect_y, rect_w, rect_h), 2)
            
            if center_marker is not None:
                cx = int((center_marker[0] * TILE_SIZE - cam_x) * zoom)
                cy = int((center_marker[1] * TILE_SIZE - cam_y) * zoom)
                pygame.draw.circle(screen, (255, 0, 0), (cx + tile_screen_size//2, cy + tile_screen_size//2), tile_screen_size//2, 3)
            
            panel = pygame.Rect(MAP_AREA_WIDTH, 0, PANEL_WIDTH, WINDOW_HEIGHT)
            pygame.draw.rect(screen, PANEL_BG_COLOR, panel)
            if mode == MODE_DECORATION:
                selection = decoration_animations
                selected = current_decoration
            else:
                selection = tile_animations
                selected = current_tile
            for i, anim in enumerate(selection):
                x = MAP_AREA_WIDTH + 10
                y = i * (TILE_SIZE + 4) + 10
                fi = (current_time // ANIM_FRAME_DURATION) % len(anim)
                img = anim[fi]
                screen.blit(img, (x, y))
                if selected == i + 1:
                    pygame.draw.rect(screen, HIGHLIGHT_COLOR, (x, y, TILE_SIZE, TILE_SIZE), 2)
            
            npc_label = font.render("NPC ID:", True, (255, 255, 255))
            screen.blit(npc_label, (npc_input_rect.x, npc_input_rect.y - 20))
            box_color = NPC_BOX_COLOR_ACTIVE if npc_input_active else NPC_BOX_COLOR_INACTIVE
            pygame.draw.rect(screen, box_color, npc_input_rect)
            pygame.draw.rect(screen, (0, 0, 0), npc_input_rect, 2)
            npc_text = font.render(npc_id_input, True, (0, 0, 0))
            screen.blit(npc_text, (npc_input_rect.x + 5, npc_input_rect.y + 5))
            
            if mode == MODE_LAYOUT:
                mode_str = "Layout"
            elif mode == MODE_COLLISION:
                mode_str = "Coll"
            elif mode == MODE_NPC:
                mode_str = "NPC"
            elif mode == MODE_DECORATION:
                mode_str = "Deco"
            mode_label = font.render("Mode: " + mode_str, True, (255, 255, 255))
            screen.blit(mode_label, (MAP_AREA_WIDTH + 10, WINDOW_HEIGHT - 150))
            vis_label = font.render("Lay: " + ("On" if show_layout else "Off") +
                                     "  Coll: " + ("On" if show_collision else "Off") +
                                     "  NPC: " + ("On" if show_npc else "Off") +
                                     "  Dec: " + ("On" if show_decorations else "Off"), True, (255, 255, 255))
            screen.blit(vis_label, (MAP_AREA_WIDTH + 10, WINDOW_HEIGHT - 130))
            instructions = [
                "Arrows: Move",
                "Scroll: Zoom/Pan",
                "SHIFT+Drag: Select",
                "Z: Set Center",
                "Q: Open Proj"
            ]
            for idx, line in enumerate(instructions):
                instr = font.render(line, True, (255, 255, 255))
                screen.blit(instr, (MAP_AREA_WIDTH + 10, WINDOW_HEIGHT - 110 + idx * 18))
            
            for btn in buttons_def:
                pygame.draw.rect(screen, BUTTON_BG_COLOR, btn["rect"])
                pygame.draw.rect(screen, BUTTON_BORDER_COLOR, btn["rect"], 2)
                btext = font.render(btn["label"], True, (0, 0, 0))
                rect = btext.get_rect(center=btn["rect"].center)
                screen.blit(btext, rect)
            
            pygame.display.flip()
            clock.tick(FPS)
    except Exception as ex:
        print("Exception occurred:", ex)
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()
