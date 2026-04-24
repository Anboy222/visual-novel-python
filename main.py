import pygame
import random
import os
import json
import time
from config import *
from story import StoryManager
from save_manager import SaveManager
from resource_manager import ResourceManager
from audio_manager import AudioManager
from ui import Button, Slider, DialogBox, ChoiceBox

# ====================== 星光 ======================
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

# ====================== 创建覆盖层 ======================
def create_overlay():
    s = pygame.Surface((WIDTH, HEIGHT))
    s.set_alpha(180)
    s.fill(BLACK)
    return s

# ====================== 页面辅助 ======================
def set_back_button_context(source_page):
    global return_to_page
    return_to_page = source_page
    btn_back.text = "返回" if source_page == "game" else "返回主菜单"

# ====================== 初始化 ======================
pygame.init()
pygame.mixer.init()
pygame.font.init()
# 初始化字体
font = pygame.font.SysFont("simhei", 40)
small_font = pygame.font.SysFont("simhei", 30)
tiny_font = pygame.font.SysFont("simhei", 20)
title_font = pygame.font.SysFont("simhei", 60)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(GAME_NAME)
clock = pygame.time.Clock()

# ====================== 初始化管理器 ======================
resource_manager = ResourceManager()
audio_manager = AudioManager(resource_manager)
story_manager = StoryManager("story.json")
save_manager = SaveManager()

# ====================== 加载资源 ======================
# 封面资源
resource_manager.load_image("cover", f"{IMG_DIR}/tupian1.png", size=(WIDTH, HEIGHT), alpha=False)
resource_manager.load_sound("click", f"{SND_DIR}/click.mp3")
resource_manager.load_music("cover_bgm", f"{SND_DIR}/bgm_cover.mp3")
for i in range(1, 6):
    resource_manager.load_music(f"bgm_{i}", f"{SND_DIR}/bgm_{i}.mp3")
# 游戏内资源
for i in range(1, 8):
    resource_manager.load_image(f"beijin{i}", f"{IMG_DIR}/beijin{i}.png", size=(WIDTH, HEIGHT), alpha=False)
for i in range(1, 6):
    resource_manager.load_image(f"lihui{i}", f"{IMG_DIR}/lihui{i}.png", alpha=True)
resource_manager.load_image("linghua1", f"{IMG_DIR}/linghua1.png", alpha=True)
resource_manager.load_image("fuqin1", f"{IMG_DIR}/fuqin1.png", alpha=True)
resource_manager.load_image("cg1", f"{IMG_DIR}/cg1.png", size=(WIDTH, HEIGHT), alpha=False)
resource_manager.load_image("cg2", f"{IMG_DIR}/cg2.png", size=(WIDTH, HEIGHT), alpha=False)
for i in range(3, 9):
    resource_manager.load_image(f"cg{i}", f"{IMG_DIR}/cg{i}.jpg", size=(WIDTH, HEIGHT), alpha=False)

# ====================== 创建UI ======================
# 主菜单按钮
btn_start = Button("开始游戏", 150, 200)
btn_load  = Button("读档",    150, 280)
btn_save  = Button("存档列表",150, 360)
btn_cg    = Button("CG鉴赏",  150, 440)
btn_set   = Button("设置",    150, 520)
btn_exit  = Button("退出游戏",150, 600)
btn_back  = Button("返回主菜单", 150, 650)

# 设置界面滑动条
s_bgm = Slider("背景音乐", 400, 220, "bgm")
s_click = Slider("点击音效", 400, 320, "click")
s_voice = Slider("人物语音", 400, 420, "voice")
sliders = [s_bgm, s_click, s_voice]

# 游戏内按钮（横向布局，置于对话框之下）
button_width = 90
button_height = 36
button_gap = 18
start_x = WIDTH//2 - (button_width*3 + button_gap*2)//2
bottom_y = HEIGHT - 46
btn_game_save = Button("存档", start_x, bottom_y, w=button_width, h=button_height, font_name="small")
btn_game_load = Button("读档", start_x + (button_width + button_gap), bottom_y, w=button_width, h=button_height, font_name="small")
btn_game_back = Button("返回", start_x + 2*(button_width + button_gap), bottom_y, w=button_width, h=button_height, font_name="small")
game_buttons = [btn_game_save, btn_game_load, btn_game_back]

# 通用UI组件
# 对话框靠底部，但保留更多下方空白给功能按键
dialog_box = DialogBox(x=0, y=HEIGHT-220, width=WIDTH, height=150)
choice_box = ChoiceBox(x=WIDTH//2-180, y_start=280, width=360)
# 确认对话框
confirm_box = ChoiceBox(x=WIDTH//2-180, y_start=HEIGHT//2-80, width=360, height=50, spacing=60)

page = "menu"
overlay = create_overlay()
show_confirm = False
return_to_page = "menu"  # 用于记录从哪个页面进入读档/存档界面

cg_list = [f"cg{i}" for i in range(1, 9)]
cg_thumbnails = {}
current_cg_view = None

# ====================== 进入游戏 ======================
def enter_game():
    global page
    page = "game"
    audio_manager.stop_bgm()
    # 获取玩家名字
    player_name = ""
    get_name = False
    while not get_name:
        screen.fill(BLACK)
        font_input = resource_manager.get_font("default")
        t1 = font_input.render("请输入你的名字：", True, WHITE)
        screen.blit(t1, (WIDTH//2 - t1.get_width()//2, 280))
        
        t2 = font_input.render(player_name, True, ORANGE)
        screen.blit(t2, (WIDTH//2 - t2.get_width()//2, 350))
        
        t3 = resource_manager.get_font("tiny").render("按 ENTER 确认", True, (180,180,180))
        screen.blit(t3, (WIDTH//2 - t3.get_width()//2, 450))
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                audio_manager.stop_bgm()
                pygame.quit()
                exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    get_name = True
                elif e.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                else:
                    if len(player_name) < 10:
                        player_name += e.unicode
        pygame.display.flip()
    # 重置剧情，开始新游戏
    story_manager.reset()
    story_manager.set_player_name(player_name)
    story_manager.reset_text_animation()

# ====================== 绘制界面函数 ======================
def draw_menu():
    # 绘制封面
    cover_img = resource_manager.get_image("cover")
    if cover_img:
        screen.blit(cover_img, (0,0))
    # 绘制星光
    draw_stars(screen)
    # 绘制标题
    title = resource_manager.get_font("title").render(GAME_NAME, True, ORANGE)
    screen.blit(title, (150, 80))
    # 绘制主菜单按钮
    for b in [btn_start, btn_load, btn_save, btn_cg, btn_set, btn_exit]:
        b.draw(resource_manager)

def draw_game():
    global show_confirm
    # 获取当前剧情内容
    story_content = story_manager.get_current_story()

    # 切换 BGM
    if story_manager.current_bgm and story_manager.current_bgm != audio_manager.current_bgm:
        audio_manager.play_bgm(story_manager.current_bgm)

    # 绘制游戏背景，优先剧情节点定义背景
    bg_name = story_manager.current_bg or "game_bg"
    bg_img = resource_manager.get_image(bg_name)
    if bg_img:
        screen.blit(bg_img, (0, 0))

    # 绘制立绘，只在剧情定义当前角色立绘时显示
    left_cg = getattr(story_manager, 'current_left_cg', None)
    right_cg = getattr(story_manager, 'current_right_cg', None)

    # 立绘自适应缩放
    max_portrait_height = int(HEIGHT * 0.78)

    def draw_char_portrait(cg_name, x, align_right=False):
        img = resource_manager.get_image(cg_name)
        if not img:
            return
        raw_w, raw_h = img.get_size()
        if raw_h == 0:
            return

        # 先按当前最大高度约束，再按默认0.86最小缩放
        scale_by_height = max_portrait_height / raw_h
        scale = min(0.86, scale_by_height) if scale_by_height < 0.86 else 0.86
        new_w = int(raw_w * scale)
        new_h = int(raw_h * scale)
        img_scaled = pygame.transform.smoothscale(img, (new_w, new_h))

        y = HEIGHT - new_h
        x = WIDTH - 40 - new_w if align_right else x
        screen.blit(img_scaled, (x, y))

    if left_cg:
        draw_char_portrait(left_cg, 40, align_right=False)
    if right_cg:
        draw_char_portrait(right_cg, 40, align_right=True)

    # 播放配音（只播放一次）
    if story_manager.current_voice and not story_manager.voice_played:
        audio_manager.play_voice(story_manager.current_voice)
        story_manager.voice_played = True

    # 更新文字动画
    story_manager.update_text_animation()
    # 左上显示发言人
    if story_manager.current_speaker:
        speaker_font = resource_manager.get_font("small")
        speaker_text = speaker_font.render(story_manager.current_speaker, True, ORANGE)
        screen.blit(speaker_text, (dialog_box.x + 20, dialog_box.y - speaker_text.get_height() - 8))

    # 绘制对话框和选项
    dialog_box.draw(resource_manager, story_manager.current_text)
    if story_manager.show_choices:
        if isinstance(story_content, dict):
            choice_texts = [c.get("text", "") if isinstance(c, dict) else str(c) for c in story_content["choices"]]
            choice_box.set_choices(choice_texts)
            choice_box.draw(resource_manager)
    # 绘制游戏内按钮
    for b in game_buttons:
        b.draw(resource_manager)

    # 绘制结局渐隐效果
    if getattr(story_manager, 'ending_name', None) and story_manager.full_text_shown:
        story_manager.ending_alpha = min(255, story_manager.ending_alpha + 1.5)
        
        black_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        black_surf.fill((0, 0, 0, int(story_manager.ending_alpha)))
        screen.blit(black_surf, (0, 0))
        
        font_title = resource_manager.get_font("title")
        if font_title:
            etxt = font_title.render(story_manager.ending_name, True, (255, 255, 255))
            etxt.set_alpha(int(story_manager.ending_alpha))
            screen.blit(etxt, (WIDTH//2 - etxt.get_width()//2, HEIGHT//2 - etxt.get_height()//2 - 50))

    # 绘制确认对话框
    if show_confirm:
        # 半透明背景
        confirm_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        confirm_overlay.fill((0,0,0,180))
        screen.blit(confirm_overlay, (0,0))
        # 标题
        font = resource_manager.get_font("small")
        t = font.render("是否存档？", True, ORANGE)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 120))
        # 选项
        confirm_box.set_choices(["是", "否"])
        confirm_box.draw(resource_manager)

def draw_save():
    cover_img = resource_manager.get_image("cover")
    if cover_img:
        screen.blit(cover_img, (0,0))
    screen.blit(overlay, (0,0))
    screen.blit(resource_manager.get_font("default").render("存档列表", True, ORANGE), (150, 80))
    # 绘制存档列表
    save_list = save_manager.get_save_list()
    y_pos = 150
    if not save_list:
        t = resource_manager.get_font("small").render("暂无存档", True, ORANGE)
        screen.blit(t, (150, y_pos))
    else:
        for save in save_list:
            save_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(save["time"]))
            save_text = resource_manager.get_font("small").render(f"{save['name']} - {save_time}", True, ORANGE)
            screen.blit(save_text, (150, y_pos))
            y_pos += 50
    btn_back.draw(resource_manager)

def draw_load():
    cover_img = resource_manager.get_image("cover")
    if cover_img:
        screen.blit(cover_img, (0,0))
    screen.blit(overlay, (0,0))
    screen.blit(resource_manager.get_font("default").render("读档", True, ORANGE), (150, 80))
    # 绘制存档列表
    save_list = save_manager.get_save_list()
    y_pos = 150
    if not save_list:
        t = resource_manager.get_font("small").render("暂无存档", True, ORANGE)
        screen.blit(t, (150, y_pos))
    else:
        for i, save in enumerate(save_list):
            save_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(save["time"]))
            save_text = resource_manager.get_font("small").render(f"{save['name']} - {save_time}", True, ORANGE)
            # 点击区域
            text_rect = save_text.get_rect(topleft=(150, y_pos))
            click_rect = pygame.Rect(text_rect.left-10, text_rect.top-5, text_rect.width+20, text_rect.height+10)
            if click_rect.collidepoint(pygame.mouse.get_pos()):
                # 悬停高亮
                pygame.draw.rect(screen, (255,165,0,100), click_rect)
            screen.blit(save_text, (150, y_pos))
            y_pos += 50
    btn_back.draw(resource_manager)

def draw_cg():
    cover_img = resource_manager.get_image("cover")
    if cover_img:
        screen.blit(cover_img, (0,0))
    screen.blit(overlay, (0,0))
    screen.blit(resource_manager.get_font("default").render("CG鉴赏", True, ORANGE), (80, 80))
    
    # 绘制缩略图
    start_x = 210
    start_y = 200
    for i, cname in enumerate(cg_list):
        row = i // 4
        col = i % 4
        x = start_x + col * 220
        y = start_y + row * 220
        
        img = resource_manager.get_image(cname)
        if img:
            if cname not in cg_thumbnails:
                cg_thumbnails[cname] = pygame.transform.smoothscale(img, (200, 150))
            screen.blit(cg_thumbnails[cname], (x, y))
            pygame.draw.rect(screen, WHITE, (x, y, 200, 150), 2)
            
            # 显示 CG 名称
            font_tiny = resource_manager.get_font("tiny")
            t = font_tiny.render(f"CG {i+1}", True, WHITE)
            screen.blit(t, (x + 100 - t.get_width()//2, y + 160))

    btn_back.draw(resource_manager)

def draw_cg_view():
    if current_cg_view:
        img = resource_manager.get_image(current_cg_view)
        if img:
            # 缩放到屏幕大小
            img_scaled = pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
            screen.blit(img_scaled, (0, 0))
            
            # 显示提示返回
            font_tiny = resource_manager.get_font("tiny")
            t = font_tiny.render("点击任意位置返回", True, WHITE)
            # 加上黑色半透明背景框便于看清
            bg_rect = pygame.Surface((t.get_width()+20, t.get_height()+10), pygame.SRCALPHA)
            bg_rect.fill((0,0,0,150))
            screen.blit(bg_rect, (WIDTH - t.get_width() - 30, HEIGHT - 40))
            screen.blit(t, (WIDTH - t.get_width() - 20, HEIGHT - 35))

def draw_setting():
    cover_img = resource_manager.get_image("cover")
    if cover_img:
        screen.blit(cover_img, (0,0))
    screen.blit(overlay, (0,0))
    screen.blit(resource_manager.get_font("default").render("设置", True, ORANGE), (150, 80))
    for s in sliders:
        s.draw(resource_manager)
    btn_back.draw(resource_manager)

# ====================== 启动BGM ======================
audio_manager.play_bgm("cover_bgm")

# ====================== 主循环 ======================
while True:
    mouse_pos = pygame.mouse.get_pos()
    # 更新按钮状态
    for b in [btn_start, btn_load, btn_save, btn_cg, btn_set, btn_exit, btn_back] + game_buttons:
        b.update()

    # 更新音量设置
    if page == "setting":
        for s in sliders:
            audio_manager.set_volume(s.key, volume[s.key])

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            audio_manager.stop_bgm()
            pygame.quit()
            exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            click_pos = event.pos
            # 按钮按下处理
            for b in [btn_start, btn_load, btn_save, btn_cg, btn_set, btn_exit, btn_back] + game_buttons:
                if b.is_clicked(click_pos):
                    b.press()
                    audio_manager.play_sound("click")
            # 滑动条设置
            if page == "setting":
                for s in sliders:
                    s.set(click_pos)

        if event.type == pygame.MOUSEBUTTONUP:
            click_pos = event.pos
            # 按钮释放处理
            for b in [btn_start, btn_load, btn_save, btn_cg, btn_set, btn_exit, btn_back] + game_buttons:
                b.release()

            # 页面切换处理
            if page == "menu":
                if btn_start.is_clicked(click_pos):
                    enter_game()
                    audio_manager.stop_bgm()
                elif btn_load.is_clicked(click_pos):
                    set_back_button_context("menu")
                    page = "load"
                elif btn_save.is_clicked(click_pos):
                    set_back_button_context("menu")
                    page = "save"
                elif btn_cg.is_clicked(click_pos):
                    page = "cg"
                elif btn_set.is_clicked(click_pos):
                    page = "setting"
                elif btn_exit.is_clicked(click_pos):
                    audio_manager.stop_bgm()
                    pygame.quit()
                    exit()

            elif page == "save":
                if btn_back.is_clicked(click_pos):
                    page = "menu"
                    audio_manager.play_bgm("cover_bgm")

            elif page == "load":
                if btn_back.is_clicked(click_pos):
                    page = return_to_page if return_to_page in ["menu", "game"] else "menu"
                    if page == "menu":
                        audio_manager.play_bgm("cover_bgm")
                    set_back_button_context(page)
                else:
                    # 处理存档点击
                    save_list = save_manager.get_save_list()
                    y_pos = 150
                    for i, save in enumerate(save_list):
                        save_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(save["time"]))
                        save_text = resource_manager.get_font("small").render(f"{save['name']} - {save_time}", True, ORANGE)
                        text_rect = save_text.get_rect(topleft=(150, y_pos))
                        click_rect = pygame.Rect(text_rect.left-10, text_rect.top-5, text_rect.width+20, text_rect.height+10)
                        if click_rect.collidepoint(click_pos):
                            # 加载该存档
                            story_data = save_manager.load_game(save["name"])
                            story_manager.load_progress(story_data)
                            page = "game"
                            audio_manager.stop_bgm()
                            break
                        y_pos += 50

            elif page == "cg":
                if btn_back.is_clicked(click_pos):
                    page = "menu"
                    audio_manager.play_bgm("cover_bgm")
                else:
                    start_x = 210
                    start_y = 200
                    for i, cname in enumerate(cg_list):
                        row = i // 4
                        col = i % 4
                        x = start_x + col * 220
                        y = start_y + row * 220
                        rect = pygame.Rect(x, y, 200, 150)
                        if rect.collidepoint(click_pos):
                            page = "cg_view"
                            current_cg_view = cname
                            audio_manager.play_sound("click")
                            break

            elif page == "cg_view":
                page = "cg"
                audio_manager.play_sound("click")

            elif page == "setting":
                if btn_back.is_clicked(click_pos):
                    page = "menu"
                    audio_manager.play_bgm("cover_bgm")

            elif page == "game":
                if show_confirm:
                    # 处理确认对话框点击
                    choice_idx = confirm_box.check_click(click_pos)
                    if choice_idx != -1:
                        if choice_idx == 0:
                            # 确认存档
                            save_name = f"save_{int(time.time() * 1000)}"
                            save_manager.save_game(save_name, story_manager.save_progress())
                        show_confirm = False
                else:
                    # 首先处理游戏内按钮，防止按键触发剧情推进
                    button_clicked = False
                    if btn_game_save.is_clicked(click_pos):
                        show_confirm = True
                        button_clicked = True
                    elif btn_game_load.is_clicked(click_pos):
                        set_back_button_context("game")
                        page = "load"
                        button_clicked = True
                    elif btn_game_back.is_clicked(click_pos):
                        page = "menu"
                        audio_manager.play_bgm("cover_bgm")
                        set_back_button_context("menu")
                        button_clicked = True

                    # 非按键交互才进入剧情逻辑
                    if not button_clicked:
                        if story_manager.show_choices:
                            choice_idx = choice_box.check_click(click_pos)
                            if choice_idx != -1:
                                audio_manager.stop_voice()
                                story_manager.choose_option(choice_idx)
                                audio_manager.play_sound("click")
                        else:
                            if not story_manager.full_text_shown:
                                # 立即显示全文本，停止配音
                                story_manager.current_text = story_manager.target_text
                                story_manager.full_text_shown = True
                                audio_manager.stop_voice()
                            else:
                                if getattr(story_manager, 'ending_name', None) is not None:
                                      if story_manager.ending_alpha >= 255:
                                          page = "menu"
                                          audio_manager.play_bgm("cover_bgm")
                                          story_manager.reset()
                                          story_manager.reset_text_animation()
                                else:
                                    audio_manager.stop_voice()
                                    story_manager.next_story()
                                    audio_manager.play_sound("click")

    # 绘制界面
    screen.fill(BLACK)
    cover_img = resource_manager.get_image("cover")

    if page == "menu":
        draw_menu()
    elif page == "game":
        draw_game()
    elif page == "save":
        draw_save()
    elif page == "load":
        draw_load()
    elif page == "cg":
        draw_cg()
    elif page == "cg_view":
        draw_cg_view()
    elif page == "setting":
        draw_setting()

    pygame.display.flip()
    clock.tick(FPS)
