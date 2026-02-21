"""
字体管理器 - 统一管理游戏字体
"""

import pygame
from engine.pixel_font import get_pixel_font


class FontManager:
    """字体管理器（单例）"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        # 尝试加载像素字体
        self.use_pixel_font = True
        try:
            self.pixel_font = get_pixel_font(scale=0.25)
            if not self.pixel_font.chars:
                self.use_pixel_font = False
        except:
            self.use_pixel_font = False
            
        # 备用系统字体
        self.sys_fonts = {}
        
        self._initialized = True
        
    def get_font(self, size=24):
        """获取字体（优先像素字体）"""
        if self.use_pixel_font:
            return self.pixel_font
            
        # 备用：系统字体
        if size not in self.sys_fonts:
            self.sys_fonts[size] = pygame.font.SysFont(None, size, bold=True)
        return self.sys_fonts[size]
        
    def render(self, text, size=24, color=(255, 255, 255), use_sys=False):
        """
        渲染文字
        :param text: 文字内容
        :param size: 字体大小（系统字体用）
        :param color: 颜色
        :param use_sys: 强制使用系统字体
        :return: Surface
        """
        if self.use_pixel_font and not use_sys:
            surface = self.pixel_font.render(text, color=color)
            if surface:
                return surface
                
        # 备用：系统字体
        font = self.get_font(size)
        if isinstance(font, pygame.font.Font):
            return font.render(text, True, color)
        return None
        
    def get_rect(self, text, size=24):
        """获取文字矩形"""
        if self.use_pixel_font:
            return self.pixel_font.get_rect(text)
            
        font = self.get_font(size)
        if isinstance(font, pygame.font.Font):
            return font.render(text, True, (255, 255, 255)).get_rect()
        return pygame.Rect(0, 0, 0, 0)


# 便捷访问
def render_text(text, size=24, color=(255, 255, 255), use_sys=False):
    """渲染文字"""
    return FontManager().render(text, size, color, use_sys)

def get_font(size=24):
    """获取字体"""
    return FontManager().get_font(size)
