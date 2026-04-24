import pygame
import os
from config import *

class ResourceManager:
    def __init__(self):
        self.images = {}
        self.sounds = {}
        self.musics = {}
        self.fonts = {}
        # 初始化字体
        self._init_fonts()

    def _init_fonts(self):
        # 加载基础字体
        self.fonts["default"] = font
        self.fonts["small"] = small_font
        self.fonts["tiny"] = tiny_font
        self.fonts["title"] = title_font

    def load_image(self, name, path, size=None, alpha=True):
        """加载图片，支持缩放和透明处理"""
        try:
            if alpha:
                img = pygame.image.load(path).convert_alpha()
            else:
                img = pygame.image.load(path).convert()
            if size:
                img = pygame.transform.scale(img, size)
            self.images[name] = img
            return img
        except Exception as e:
            print(f"加载图片失败 {path}: {e}")
            return None

    def load_sound(self, name, path):
        """加载音效（短音频）"""
        try:
            sound = pygame.mixer.Sound(path)
            self.sounds[name] = sound
            return sound
        except Exception as e:
            print(f"加载音效失败 {path}: {e}")
            return None

    def load_music(self, name, path):
        """加载背景音乐（长音频）"""
        try:
            # 背景音乐使用pygame.mixer.music加载，不需要存储在字典中，直接返回路径
            self.musics[name] = path
            return path
        except Exception as e:
            print(f"加载背景音乐失败 {path}: {e}")
            return None

    def get_image(self, name):
        """获取已加载的图片"""
        return self.images.get(name, None)

    def get_sound(self, name):
        """获取已加载的音效"""
        sound = self.sounds.get(name)
        if sound:
            return sound

        # 懒加载：支持仅写文件名（无扩展名）和带扩展名两种写法
        candidates = []
        if isinstance(name, str) and name:
            if os.path.splitext(name)[1]:
                candidates.append(name)
            else:
                for ext in (".wav", ".mp3", ".ogg"):
                    candidates.append(name + ext)

        for filename in candidates:
            path = os.path.join(SND_DIR, filename)
            if os.path.exists(path):
                loaded = self.load_sound(name, path)
                if loaded:
                    return loaded
        return None

    def get_music_path(self, name):
        """获取背景音乐路径"""
        return self.musics.get(name, None)

    def get_font(self, name):
        """获取字体"""
        return self.fonts.get(name, self.fonts["default"])
