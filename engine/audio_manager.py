"""
音效管理器 - 管理游戏中的所有音效和音乐
"""

import pygame
import os
import random
from typing import Dict, List, Optional


class AudioManager:
    """音效管理器（单例模式）"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        # 初始化 pygame 音频
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        
        # 音量设置 (0.0 - 1.0)
        self.master_volume = 0.8
        self.sfx_volume = 1.0
        self.bgm_volume = 0.6
        self.voice_volume = 1.0
        
        # 音效缓存
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.sound_categories: Dict[str, List[str]] = {
            'hit': [],      # 受击音效
            'attack': [],   # 攻击音效
            'block': [],    # 防御音效
            'jump': [],     # 跳跃音效
            'skill': [],    # 技能音效
            'ui': [],       # UI音效
            'voice': [],    # 人声
        }
        
        # 当前播放的BGM
        self.current_bgm: Optional[str] = None
        
        # 声道限制（避免过多音效同时播放）
        self.max_channels = 16
        pygame.mixer.set_num_channels(self.max_channels)
        
        # 预留专用声道
        self.bgm_channel = pygame.mixer.Channel(0)      # BGM专用
        self.voice_channel = pygame.mixer.Channel(1)    # 人声专用
        self.ui_channel = pygame.mixer.Channel(2)       # UI专用
        # 其余声道(3-15)用于游戏音效
        
        self._initialized = True
        self._load_all_sounds()
        
    def _load_all_sounds(self):
        """加载所有音效文件"""
        base_path = "assets/sounds"
        
        if not os.path.exists(base_path):
            print(f"[Audio] Sounds directory not found: {base_path}")
            return
            
        # 遍历每个分类目录
        for category in self.sound_categories.keys():
            category_path = os.path.join(base_path, category)
            if not os.path.exists(category_path):
                continue
                
            # 加载该目录下的所有音效
            for filename in os.listdir(category_path):
                if filename.endswith(('.wav', '.ogg', '.mp3')):
                    filepath = os.path.join(category_path, filename)
                    sound_name = f"{category}/{filename}"
                    
                    try:
                        sound = pygame.mixer.Sound(filepath)
                        self.sounds[sound_name] = sound
                        self.sound_categories[category].append(sound_name)
                        print(f"[Audio] Loaded: {sound_name}")
                    except Exception as e:
                        print(f"[Audio] Failed to load {sound_name}: {e}")
                        
        print(f"[Audio] Total sounds loaded: {len(self.sounds)}")
        
    def play_sfx(self, category: str, sound_name: str = None, 
                 volume: float = 1.0, pan: float = 0.0) -> bool:
        """
        播放音效
        
        :param category: 音效分类 ('hit', 'attack', 'block', 'jump', 'skill', 'ui', 'voice')
        :param sound_name: 具体音效名，None则随机播放该分类
        :param volume: 音量倍率 (0.0 - 1.0)
        :param pan: 声道平衡 (-1.0左, 0.0中, 1.0右)
        :return: 是否成功播放
        """
        if category not in self.sound_categories:
            return False
            
        sounds = self.sound_categories[category]
        if not sounds:
            return False
            
        # 随机选择或指定音效
        if sound_name is None:
            sound_key = random.choice(sounds)
        else:
            sound_key = f"{category}/{sound_name}"
            if sound_key not in self.sounds:
                return False
                
        sound = self.sounds[sound_key]
        
        # 计算最终音量
        final_volume = self.master_volume * self.sfx_volume * volume
        
        # 根据声道调整音量（简单实现）
        if pan < 0:  # 偏左
            left_vol = final_volume
            right_vol = final_volume * (1.0 + pan)  # pan是负数，所以是减小
        elif pan > 0:  # 偏右
            left_vol = final_volume * (1.0 - pan)
            right_vol = final_volume
        else:
            left_vol = right_vol = final_volume
            
        # 找到空闲声道播放
        channel = pygame.mixer.find_channel()
        if channel:
            channel.set_volume(left_vol, right_vol)
            channel.play(sound)
            return True
        return False
        
    def play_hit(self, intensity: str = 'light', position_x: float = 0.5) -> bool:
        """
        播放受击音效
        
        :param intensity: 'light'(轻), 'medium'(中), 'heavy'(重)
        :param position_x: 角色位置 (0.0-1.0，用于声道平衡)
        """
        # 根据强度选择音效
        hit_sounds = self.sound_categories['hit']
        if not hit_sounds:
            return False
            
        # 映射强度到音效索引（如果有多个）
        intensity_map = {
            'light': [0],      # 使用第1个
            'medium': [1, 2],  # 使用第2-3个
            'heavy': [3, 4]    # 使用第4-5个
        }
        
        indices = intensity_map.get(intensity, [0])
        available = [hit_sounds[i] for i in indices if i < len(hit_sounds)]
        
        if not available:
            available = hit_sounds
            
        sound_key = random.choice(available)
        sound = self.sounds[sound_key]
        
        # 根据位置计算声道平衡
        pan = (position_x - 0.5) * 2  # 0.5 -> 0, 0 -> -1, 1 -> 1
        
        final_volume = self.master_volume * self.sfx_volume
        if intensity == 'heavy':
            final_volume *= 1.2
        elif intensity == 'light':
            final_volume *= 0.8
            
        # 计算左右声道
        if pan < 0:
            left_vol, right_vol = final_volume, final_volume * (1.0 + pan)
        else:
            left_vol, right_vol = final_volume * (1.0 - pan), final_volume
            
        channel = pygame.mixer.find_channel()
        if channel:
            channel.set_volume(left_vol, right_vol)
            channel.play(sound)
            return True
        return False
        
    def play_attack(self, attack_type: str = 'punch') -> bool:
        """
        播放攻击音效
        
        :param attack_type: 'punch'(拳), 'kick'(脚), 'special'(特殊)
        """
        sounds = self.sound_categories['attack']
        if not sounds:
            return False
            
        sound_key = random.choice(sounds)
        return self._play_sound(sound_key, self.sfx_volume)
        
    def play_ui(self, ui_type: str) -> bool:
        """
        播放UI音效
        
        :param ui_type: 'select', 'confirm', 'cancel', 'pause'
        """
        sound_name = f"ui/{ui_type}"
        if sound_name not in self.sounds:
            return False
        return self._play_sound(sound_name, self.sfx_volume, self.ui_channel)
        
    def play_voice(self, voice_type: str) -> bool:
        """
        播放人声
        
        :param voice_type: 'ko', 'win', 'skill', 'jump'
        """
        sounds = [s for s in self.sound_categories['voice'] 
                  if voice_type in s.lower()]
        if not sounds:
            return False
            
        sound_key = random.choice(sounds)
        return self._play_sound(sound_key, self.voice_volume, self.voice_channel)
        
    def _play_sound(self, sound_key: str, volume: float, 
                    channel: pygame.mixer.Channel = None) -> bool:
        """内部播放方法"""
        if sound_key not in self.sounds:
            return False
            
        sound = self.sounds[sound_key]
        final_volume = self.master_volume * volume
        
        if channel:
            channel.set_volume(final_volume)
            channel.play(sound)
        else:
            channel = pygame.mixer.find_channel()
            if channel:
                channel.set_volume(final_volume)
                channel.play(sound)
            else:
                return False
        return True
        
    def play_bgm(self, bgm_name: str, loops: int = -1, fade_ms: int = 500):
        """
        播放背景音乐
        
        :param bgm_name: BGM文件名（不含路径）
        :param loops: 循环次数，-1为无限
        :param fade_ms: 淡入时间（毫秒）
        """
        bgm_path = f"assets/sounds/bgm/{bgm_name}"
        if not os.path.exists(bgm_path):
            print(f"[Audio] BGM not found: {bgm_path}")
            return
            
        try:
            # 如果正在播放同一首，不重复
            if self.current_bgm == bgm_name and pygame.mixer.music.get_busy():
                return
                
            pygame.mixer.music.load(bgm_path)
            pygame.mixer.music.set_volume(self.master_volume * self.bgm_volume)
            pygame.mixer.music.play(loops, fade_ms=fade_ms)
            self.current_bgm = bgm_name
        except Exception as e:
            print(f"[Audio] Failed to play BGM {bgm_name}: {e}")
            
    def stop_bgm(self, fade_ms: int = 500):
        """停止背景音乐"""
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.fadeout(fade_ms)
        self.current_bgm = None
        
    def pause_bgm(self):
        """暂停背景音乐"""
        pygame.mixer.music.pause()
        
    def resume_bgm(self):
        """恢复背景音乐"""
        pygame.mixer.music.unpause()
        
    def set_master_volume(self, volume: float):
        """设置主音量"""
        self.master_volume = max(0.0, min(1.0, volume))
        # 更新BGM音量
        pygame.mixer.music.set_volume(self.master_volume * self.bgm_volume)
        
    def set_sfx_volume(self, volume: float):
        """设置音效音量"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        
    def set_bgm_volume(self, volume: float):
        """设置BGM音量"""
        self.bgm_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.master_volume * self.bgm_volume)
        
    def set_voice_volume(self, volume: float):
        """设置人声音量"""
        self.voice_volume = max(0.0, min(1.0, volume))
        
    def stop_all_sfx(self):
        """停止所有音效"""
        pygame.mixer.stop()
        
    def is_busy(self) -> bool:
        """是否有音效在播放"""
        return pygame.mixer.get_busy()


# 全局访问点
def get_audio() -> AudioManager:
    """获取音效管理器实例"""
    return AudioManager()
