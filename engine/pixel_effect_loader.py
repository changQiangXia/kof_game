"""
像素特效加载器 - 加载和播放像素风格的帧动画特效
"""

import pygame
import os
from glob import glob


class PixelAnimation:
    """像素帧动画"""
    def __init__(self, frames, frame_duration=3, scale=2.0):
        self.frames = frames  # [Surface, ...]
        self.frame_duration = frame_duration
        self.scale = scale
        self.total_frames = len(frames)
        
        # 缩放帧
        if scale != 1.0:
            self.frames = [
                pygame.transform.scale(f, (int(f.get_width() * scale), int(f.get_height() * scale)))
                for f in self.frames
            ]
    
    def get_frame(self, index):
        if index >= self.total_frames:
            return None
        return self.frames[index]


class PixelEffectLoader:
    """像素特效加载器"""
    def __init__(self, base_path="assets/effects"):
        self.base_path = base_path
        self.animations = {}
        self._load_all()
    
    def _load_all(self):
        """加载所有特效"""
        effect_types = ['lightning', 'firebomb', 'darkbolt', 'spark']
        
        for effect_type in effect_types:
            path = os.path.join(self.base_path, effect_type)
            if os.path.exists(path):
                frames = self._load_frames(path)
                if frames:
                    # 根据特效类型设置不同参数
                    if effect_type == 'lightning':
                        anim = PixelAnimation(frames, frame_duration=2, scale=3.0)
                    elif effect_type == 'firebomb':
                        anim = PixelAnimation(frames, frame_duration=2, scale=2.5)
                    elif effect_type == 'darkbolt':
                        anim = PixelAnimation(frames, frame_duration=2, scale=2.0)
                    else:  # spark
                        anim = PixelAnimation(frames, frame_duration=3, scale=1.5)
                    
                    self.animations[effect_type] = anim
                    print(f"[PixelEffect] Loaded {effect_type}: {len(frames)} frames")
    
    def _load_frames(self, folder_path):
        """加载文件夹中的所有帧"""
        frames = []
        # 获取所有png文件并排序
        files = sorted(glob(os.path.join(folder_path, "*.png")),
                      key=lambda x: int(''.join(filter(str.isdigit, os.path.basename(x))) or '0'))
        
        for filepath in files:
            try:
                frame = pygame.image.load(filepath).convert_alpha()
                frames.append(frame)
            except Exception as e:
                print(f"[PixelEffect] Failed to load {filepath}: {e}")
        
        return frames
    
    def get_animation(self, name):
        """获取动画"""
        return self.animations.get(name)


class PixelEffect:
    """像素特效实例（用于在游戏中播放）"""
    def __init__(self, animation, x, y, facing_right=True):
        self.animation = animation
        self.x = x
        self.y = y
        self.facing_right = facing_right
        self.current_frame = 0
        self.timer = 0
        self.active = True
        
    def update(self):
        if not self.active or not self.animation:
            return
            
        self.timer += 1
        if self.timer >= self.animation.frame_duration:
            self.timer = 0
            self.current_frame += 1
            
            if self.current_frame >= self.animation.total_frames:
                self.active = False
    
    def draw(self, screen):
        if not self.active:
            return
            
        frame = self.animation.get_frame(self.current_frame)
        if frame:
            # 根据朝向翻转
            if not self.facing_right:
                frame = pygame.transform.flip(frame, True, False)
            
            # 居中绘制
            rect = frame.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(frame, rect)
    
    def is_finished(self):
        return not self.active
