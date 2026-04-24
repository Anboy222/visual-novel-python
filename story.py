import pygame
import json
from config import *

class StoryManager:
    def __init__(self, story_file="story.json"):
        self.story_step = 0
        self.player_name = ""
        self.show_choices = False
        self.current_text = ""
        self.text_speed = 35
        self.last_text_time = 0
        self.full_text_shown = False
        self.target_text = ""
        
        self.flags = set()

        self.story_data = {}
        self.current_bg = None
        self.current_cg = None
        self.current_left_cg = None
        self.current_right_cg = None
        self.current_voice = None
        self.current_bgm = None
        self.current_speaker = None
        self.voice_played = False
        self.current_node_id = None
        self.load_story(story_file)

    def load_story(self, story_file):
        """从 JSON 脚本加载剧情，支持版本化扩展"""
        try:
            with open(story_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 支持列表或字典格式
                if isinstance(data, list):
                    self.story_data = {item["id"]: item for item in data}
                elif isinstance(data, dict):
                    self.story_data = data
                else:
                    raise ValueError("Story data must be list or dict")
        except Exception as e:
            print(f"加载剧情脚本失败 {story_file}: {e}")
            self.story_data = {}

    def reset(self):
        """重置剧情进度，开始新游戏"""
        self.story_step = 0
        self.player_name = ""
        self.show_choices = False
        self.current_text = ""
        self.text_speed = 35
        self.last_text_time = 0
        self.full_text_shown = False
        self.target_text = ""
        self.flags = set()
        self.current_bg = None
        self.current_cg = None
        self.current_left_cg = None
        self.current_right_cg = None
        self.current_voice = None
        self.current_bgm = None
        self.current_speaker = None
        self.voice_played = False
        self.current_node_id = None

    def set_player_name(self, name):
        """设置玩家名字"""
        self.player_name = name if name else "Traveler"

    def reset_text_animation(self):
        self.current_text = ""
        self.full_text_shown = False
        self.last_text_time = pygame.time.get_ticks()

    def update_text_animation(self):
        now = pygame.time.get_ticks()
        if not self.full_text_shown and now - self.last_text_time > self.text_speed:
            if len(self.current_text) < len(self.target_text):
                self.current_text = self.target_text[:len(self.current_text) + 1]
                self.last_text_time = now
            else:
                self.full_text_shown = True

    def get_current_story(self):
        self.show_choices = False
        node = self.story_data.get(self.story_step)
        if not node:
            return "剧情结束。"

        if "set_flag" in node:
            self.flags.add(node["set_flag"])

        if node.get("condition") is True:
            reqs = node.get("req", [])
            if all(r in self.flags for r in reqs):
                self.story_step = node.get("pass_next")
            else:
                self.story_step = node.get("fail_next")
            return self.get_current_story()

        if self.current_node_id != self.story_step:
            self.current_node_id = self.story_step
            self.current_bg = node.get("bg")
            self.current_cg = node.get("cg")
            self.current_left_cg = node.get("left_cg")
            self.current_right_cg = node.get("right_cg")
            self.current_voice = node.get("voice")
            self.current_bgm = node.get("bgm")
            raw_speaker = node.get("speaker")
            self.current_speaker = raw_speaker.replace("{player}", self.player_name).replace("旅行者", self.player_name) if raw_speaker else None
            # 只在进入新节点时允许播放一次配音，防止每帧重复播放
            self.voice_played = False

        raw_text = node.get("text", "")
        new_ending = node.get("ending")
        if new_ending and new_ending != getattr(self, "current_ending_id", None):
            self.current_ending_id = new_ending
            self.ending_name = new_ending
            self.ending_alpha = 0
        elif not new_ending:
            self.current_ending_id = None
            self.ending_name = None
            self.ending_alpha = 0
        self.target_text = raw_text.replace("{player}", self.player_name).replace("旅行者", self.player_name)

        if "choices" in node:
            self.show_choices = True
            return {"text": self.target_text, "choices": node.get("choices", [])}

        return self.target_text

    def next_story(self):
        if not self.show_choices and self.full_text_shown:
            node = self.story_data.get(self.story_step, {})
            next_step = node.get("next")
            if next_step is not None:
                self.story_step = next_step
            else:
                self.story_step += 1
            self.reset_text_animation()
            return True
        return False

    def choose_option(self, choice_index):
        node = self.story_data.get(self.story_step, {})
        choices = node.get("choices", [])
        if 0 <= choice_index < len(choices):
            self.story_step = choices[choice_index].get("next", self.story_step)
            self.show_choices = False
            self.reset_text_animation()
            return True
        return False

    def save_progress(self):
        return {
            "story_step": self.story_step,
            "player_name": self.player_name,
            "current_text": self.current_text,
            "full_text_shown": self.full_text_shown,
            "current_bg": self.current_bg,
            "current_cg": self.current_cg,
            "flags": list(self.flags)
        }

    def load_progress(self, data):
        self.story_step = data.get("story_step", 0)
        self.player_name = data.get("player_name", "")
        saved_text = data.get("current_text", "")
        saved_full_text_shown = data.get("full_text_shown", False)
        self.current_bg = data.get("current_bg")
        self.current_cg = data.get("current_cg")
        self.flags = set(data.get("flags", []))
        self.current_node_id = None
        self.voice_played = False

        # 先刷新节点状态和目标文本，再恢复读档时的文本进度。
        self.get_current_story()

        if saved_full_text_shown:
            self.current_text = self.target_text
            self.full_text_shown = True
        else:
            if isinstance(saved_text, str) and self.target_text.startswith(saved_text):
                self.current_text = saved_text
            else:
                self.current_text = ""
            self.full_text_shown = len(self.current_text) >= len(self.target_text)

        self.last_text_time = pygame.time.get_ticks()
