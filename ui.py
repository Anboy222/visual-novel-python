import pygame
from config import *

class Button:
    def __init__(self, text, x, y, w=300, h=60, font_name="default"):
        self.text = text
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, w, h)
        self.scale = 1.0
        self.target = 1.0
        self.speed = 0.12
        self.font_name = font_name

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def press(self):
        self.scale = 0.8
        self.target = 0.8

    def release(self):
        self.target = 1.0

    def update(self):
        if self.scale < self.target:
            self.scale += self.speed
        if self.scale > self.target:
            self.scale = self.target

    def draw(self, resource_manager):
        screen = pygame.display.get_surface()
        # 绘制半透明背景（透明度调低）
        bg = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        bg.fill((20, 20, 20, 140))
        screen.blit(bg, (self.x, self.y))
        # 外边框
        pygame.draw.rect(screen, ORANGE, self.rect, 2)

        font = resource_manager.get_font(self.font_name)
        txt = font.render(self.text, True, ORANGE)
        w = int(txt.get_width() * self.scale)
        h = int(txt.get_height() * self.scale)
        scaled = pygame.transform.scale(txt, (w, h))
        cx = self.x + self.rect.width//2
        cy = self.y + self.rect.height//2
        screen.blit(scaled, (cx - w//2, cy - h//2))

class Slider:
    def __init__(self, label, x, y, vol_key, w=400, h=6, font_name="tiny"):
        self.label = label
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.key = vol_key
        self.rect = pygame.Rect(x, y, self.w, self.h)
        self.font_name = font_name

    def draw(self, resource_manager):
        screen = pygame.display.get_surface()
        pygame.draw.rect(screen, (70,70,70), self.rect)
        fill = int(self.w * volume[self.key])
        pygame.draw.rect(screen, ORANGE, (self.x, self.y, fill, self.h))
        font = resource_manager.get_font(self.font_name)
        t = font.render(f"{self.label}：{int(volume[self.key]*100)}%", True, ORANGE)
        screen.blit(t, (self.x, self.y-35))

    def set(self, pos):
        if self.rect.collidepoint(pos):
            volume[self.key] = max(0, min(1, (pos[0]-self.x)/self.w))

class DialogBox:
    """对话框组件，用于显示剧情文本"""
    def __init__(self, x=0, y=None, width=WIDTH, height=160):
        self.x = x
        self.y = y if y is not None else HEIGHT - height
        self.width = width
        self.height = height
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.surface.fill((0, 0, 0, 130))

    def draw(self, resource_manager, text):
        screen = pygame.display.get_surface()
        # 背景与边框（更透明）
        bg = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 40))
        screen.blit(bg, (self.x, self.y))
        pygame.draw.rect(screen, ORANGE, (self.x, self.y, self.width, self.height), 2)
        inner_bg = pygame.Surface((self.width-8, self.height-8), pygame.SRCALPHA)
        inner_bg.fill((10, 10, 10, 60))
        screen.blit(inner_bg, (self.x+4, self.y+4))
        font = resource_manager.get_font("tiny")
        y_pos = self.y + 28
        max_width = self.width - 100
        max_height = self.height - 40

        # 处理换行：先按句号分句，再按宽度分行
        def wrap_line(line):
            wrapped = []
            cur = ""
            for ch in line:
                test = cur + ch
                if font.size(test)[0] > max_width:
                    if cur:
                        wrapped.append(cur)
                        cur = ch
                    else:
                        wrapped.append(ch)
                        cur = ""
                else:
                    cur = test
            if cur:
                wrapped.append(cur)
            return wrapped

        # 处理原始文本换行和自动换行，不按句号拆分
        raw_blocks = text.splitlines()
        for block in raw_blocks:
            block = block.strip()
            if not block:
                continue
            for sub_line in wrap_line(block):
                if y_pos - self.y > max_height:
                    return
                ren = font.render(sub_line, True, WHITE)
                screen.blit(ren, (self.x + 20, y_pos))
                y_pos += font.get_height() + 8

class ChoiceBox:
    """选项框组件，用于显示剧情选项"""
    def __init__(self, x=None, y_start=280, width=360, height=60, spacing=90):
        self.x = x if x is not None else WIDTH // 2 - width//2
        self.y_start = y_start
        self.width = width
        self.height = height
        self.spacing = spacing
        self.buttons = []

    def set_choices(self, choices):
        """设置选项列表"""
        self.buttons = []
        for i, choice in enumerate(choices):
            btn = Button(choice, self.x, self.y_start + i*self.spacing, self.width, self.height)
            self.buttons.append(btn)

    def draw(self, resource_manager):
        screen = pygame.display.get_surface()
        for btn in self.buttons:
            # 绘制选项背景（更透明）
            bg = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 100))
            screen.blit(bg, (btn.x, btn.y))
            pygame.draw.rect(screen, ORANGE, (btn.x, btn.y, self.width, self.height), 2)

            # 文字自动换行，字体小一点，居中显示
            font = resource_manager.get_font("tiny")
            text = btn.text
            max_line_width = self.width - 30
            lines = []
            cur = ""
            for ch in text:
                if font.size(cur + ch)[0] <= max_line_width:
                    cur += ch
                else:
                    lines.append(cur)
                    cur = ch
            if cur:
                lines.append(cur)

            total_text_h = len(lines) * (font.get_height() + 4) - 4
            start_y = btn.y + (self.height - total_text_h) // 2
            for i, line in enumerate(lines):
                txt = font.render(line, True, ORANGE)
                tx = btn.x + (self.width - txt.get_width()) // 2
                ty = start_y + i * (font.get_height() + 4)
                screen.blit(txt, (tx, ty))

    def check_click(self, pos):
        """检查选项点击，返回选项索引"""
        for i, btn in enumerate(self.buttons):
            if btn.is_clicked(pos):
                return i
        return -1
