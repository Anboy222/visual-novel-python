import pygame
import random
from config import *

# ====================== 星光效果 ======================
stars = []
for _ in range(100):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    speed = random.uniform(0.2, 0.8)
    size = random.randint(1, 3)
    stars.append([x, y, speed, size])

def draw_stars(screen):
    for s in stars:
        s[1] += s[2]
        if s[1] > HEIGHT:
            s[1] = 0
            s[0] = random.randint(0, WIDTH)
        pygame.draw.circle(screen, WHITE, (s[0], int(s[1])), s[3])

# ====================== 覆盖层 ======================
def create_overlay():
    s = pygame.Surface((WIDTH, HEIGHT))
    s.set_alpha(180)
    s.fill(BLACK)
    return s
