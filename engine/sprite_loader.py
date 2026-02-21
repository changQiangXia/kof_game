"""
精灵图加载器 - 加载和切分角色动画
"""

import pygame
import os


class SpriteAnimation:
    """单个动画（包含多帧）"""
    def __init__(self, frames, frame_duration=6, loop=True):
        self.frames = frames  # [Surface, Surface, ...]
        self.frame_duration = frame_duration  # 每帧持续多少游戏帧
        self.total_frames = len(frames)
        self.loop = loop  # 是否循环播放
        
    def get_frame(self, frame_index):
        """获取指定帧"""
        if self.total_frames == 0:
            return None
        if self.loop:
            return self.frames[frame_index % self.total_frames]
        else:
            # 不循环：停在最后一帧
            if frame_index >= self.total_frames:
                return self.frames[-1]
            return self.frames[frame_index]
        
    def get_duration(self):
        """获取动画总时长（游戏帧数）"""
        return self.total_frames * self.frame_duration
        
    def is_finished(self, frame_index):
        """检查动画是否播放完毕（用于非循环动画）"""
        return not self.loop and frame_index >= self.total_frames


class CharacterSprites:
    """角色所有动画的集合"""
    def __init__(self, character_name, base_path="assets/character"):
        self.character_name = character_name
        self.base_path = os.path.join(base_path, character_name)
        self.animations = {}
        
        # 加载所有动画
        self._load_animations()
        
    def _load_animations(self):
        """加载所有动画文件"""
        animation_files = {
            'idle': ('Idle.png', 5, 8, True),
            'walk': ('run.png', 8, 5, True),
            'attack1': ('Attack1.png', 11, 5, False),
            'attack2': ('Attack2.png', 6, 5, False),
            'hit': ('Hit.png', 3, 8, False),
            'death': ('Death.png', 7, 10, False),
            'jump': ('Jump.png', 5, 8, False),  # 跳跃不循环，接fall_loop
            'fall_loop': ('fall loop.png', 4, 6, True),  # 空中下落循环
            'land': ('land.png', 2, 8, False),  # 落地缓冲
            'parry': ('Parry.png', 6, 5, True),  # 防御/格挡（原来是4帧，实际6帧）
            'start_run': ('Start run.png', 1, 5, False),  # 起跑
        }
        
        for anim_name, (filename, frame_count, duration, loop) in animation_files.items():
            filepath = os.path.join(self.base_path, filename)
            if os.path.exists(filepath):
                frames = self._load_sprite_sheet(filepath, frame_count)
                if frames:
                    self.animations[anim_name] = SpriteAnimation(frames, duration, loop)
                    print(f"Loaded {anim_name}: {len(frames)} frames, loop={loop}")
                else:
                    print(f"Failed to load {anim_name}")
            else:
                print(f"File not found: {filepath}")
                
    def _load_sprite_sheet(self, filepath, frame_count):
        """加载精灵图并切分"""
        try:
            sprite_sheet = pygame.image.load(filepath).convert_alpha()
            width, height = sprite_sheet.get_size()
            
            # 计算每帧宽度
            frame_width = width // frame_count
            frame_height = height
            
            frames = []
            for i in range(frame_count):
                # 切分每一帧
                frame = sprite_sheet.subsurface((
                    i * frame_width, 0,
                    frame_width, frame_height
                ))
                frames.append(frame)
                
            return frames
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
            return []
            
    def get_animation(self, name):
        """获取指定动画"""
        return self.animations.get(name)
        
    def has_animation(self, name):
        """检查是否有指定动画"""
        return name in self.animations


class AnimatedCharacter:
    """带动画的角色（替换原来的色块绘制）"""
    def __init__(self, sprites, facing_right=True):
        self.sprites = sprites
        self.facing_right = facing_right
        
        # 当前动画
        self.current_anim_name = 'idle'
        self.current_anim = sprites.get_animation('idle')
        self.anim_frame = 0  # 当前动画帧
        self.anim_timer = 0  # 动画计时器
        
        # 缩放（根据游戏需要调整大小）
        self.scale = 2.0  # 放大2倍
        
    def set_animation(self, name, force=False):
        """切换动画"""
        if name == self.current_anim_name and not force:
            return
            
        if self.sprites.has_animation(name):
            self.current_anim_name = name
            self.current_anim = self.sprites.get_animation(name)
            self.anim_frame = 0
            self.anim_timer = 0
            
    def update(self):
        """更新动画"""
        if not self.current_anim:
            return
            
        # 检查非循环动画是否播放完毕
        if not self.current_anim.loop and self.current_anim.is_finished(self.anim_frame):
            # 死亡动画播放完毕后停在最后一帧
            if self.current_anim_name == 'death':
                return
            # 其他动画（攻击/受击）不自动切回idle，由外部逻辑控制
            # 这样可以避免空中攻击闪烁问题
            pass
            
        self.anim_timer += 1
        
        # 切换帧
        if self.anim_timer >= self.current_anim.frame_duration:
            self.anim_timer = 0
            self.anim_frame += 1
                
    def get_current_frame(self):
        """获取当前帧（考虑朝向）"""
        if not self.current_anim:
            return None
            
        frame = self.current_anim.get_frame(self.anim_frame)
        if not frame:
            return None
            
        # 缩放
        if self.scale != 1.0:
            w, h = frame.get_size()
            frame = pygame.transform.scale(frame, (int(w * self.scale), int(h * self.scale)))
            
        # 翻转（如果不朝右）
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
            
        return frame
        
    def get_frame_size(self):
        """获取当前帧尺寸"""
        frame = self.get_current_frame()
        if frame:
            return frame.get_size()
        return (80, 120)  # 默认尺寸
