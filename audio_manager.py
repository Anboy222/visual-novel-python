import pygame
from config import volume

class AudioManager:
    def __init__(self, resource_manager):
        self.resource_manager = resource_manager
        self.current_bgm = None
        # 初始化音量
        self.set_volume("bgm", volume["bgm"])
        self.set_volume("click", volume["click"])
        self.set_volume("voice", volume["voice"])

    def play_bgm(self, music_name, loop=True):
        """播放背景音乐"""
        music_path = self.resource_manager.get_music_path(music_name)
        if music_path:
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(volume["bgm"])
                pygame.mixer.music.play(-1 if loop else 0)
                self.current_bgm = music_name
            except Exception as e:
                print(f"播放背景音乐失败 {music_name}: {e}")

    def stop_bgm(self):
        """停止背景音乐"""
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        self.current_bgm = None

    def play_sound(self, sound_name):
        """播放音效"""
        sound = self.resource_manager.get_sound(sound_name)
        if sound:
            sound.set_volume(volume["click"])
            sound.play()

    def play_voice(self, voice_name):
        """播放配音"""
        voice = self.resource_manager.get_sound(voice_name)
        if voice:
            voice.set_volume(volume["voice"])
            voice.play()

    def set_volume(self, audio_type, value):
        """设置音量"""
        volume[audio_type] = max(0, min(1, value))
        if audio_type == "bgm" and self.current_bgm:
            pygame.mixer.music.set_volume(volume["bgm"])

    def stop_voice(self):
        """停止所有配音和音效，保留 BGM"""
        pygame.mixer.stop()

    def get_volume(self, audio_type):
        """获取音量"""
        return volume.get(audio_type, 0.5)
