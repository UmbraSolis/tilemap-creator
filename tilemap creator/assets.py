import pygame
from config import TILE_SIZE

def load_tiles():
    """Ładuje tilemap.png i dzieli ją na animacje kafelków (16x16, 6 kolumn)."""
    try:
        tilemap = pygame.image.load("tilemap.png").convert_alpha()
    except Exception as e:
        print("Error loading tilemap.png:", e)
        pygame.quit()
        exit()
    columns = 6
    rows = tilemap.get_height() // TILE_SIZE
    tile_animations = []
    for row in range(rows):
        frames = []
        for col in range(columns):
            rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            frames.append(tilemap.subsurface(rect).copy())
        tile_animations.append(frames)
    return tile_animations

def load_decorations():
    """Ładuje decorations.png i dzieli ją na dekoracje (16x16, 6 kolumn)."""
    try:
        deco_img = pygame.image.load("decorations.png").convert_alpha()
    except Exception as e:
        print("Error loading decorations.png:", e)
        return []
    columns = 6
    rows = deco_img.get_height() // TILE_SIZE
    decoration_animations = []
    for row in range(rows):
        frames = []
        for col in range(columns):
            rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            frames.append(deco_img.subsurface(rect).copy())
        decoration_animations.append(frames)
    return decoration_animations
