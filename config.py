import pygame

# ====================== 基础设置 ======================
WIDTH = 1280
HEIGHT = 720
FPS = 60
GAME_NAME = "烟花绽放之时"

# ====================== 颜色 ======================
BLACK = (0, 0, 0)
WHITE = (255,255,255)
ORANGE = (255, 165, 0)

# ====================== 字体 ======================
pygame.font.init()
font = pygame.font.SysFont("simhei", 50)
small_font = pygame.font.SysFont("simhei", 36)
tiny_font = pygame.font.SysFont("simhei", 28)

try:
    title_font = pygame.font.Font("font.ttf", 80)
except:
    title_font = pygame.font.SysFont("kaiti", 80)

# ====================== 资源目录 ======================
IMG_DIR = "图片文件"
SND_DIR = "声音"

# ====================== 音量 ======================
volume = {
    "bgm": 0.7,
    "click": 0.25,
    "voice": 0.25
}