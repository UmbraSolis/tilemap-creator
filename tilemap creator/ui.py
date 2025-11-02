import pygame
from config import MAP_AREA_WIDTH

def update_buttons_rects(buttons_def, base_y, button_width, button_height, gap_x, gap_y):
    for i, btn in enumerate(buttons_def):
        row = i // 2
        col = i % 2
        x = MAP_AREA_WIDTH + 10 + col * (button_width + gap_x)
        y = base_y + row * (button_height + gap_y)
        btn["rect"] = pygame.Rect(x, y, button_width, button_height)
