"""
像素字体渲染器 - 使用PNG精灵图渲染文字
"""

import pygame
import os


class PixelFont:
    """像素字体"""
    def __init__(self, base_path="assets/fonts/flame_blocky_font/All_Characters", scale=0.25):
        self.base_path = base_path
        self.scale = scale
        self.chars = {}
        self.char_width = 0
        self.char_height = 0
        self._load_chars()
        
    def _load_chars(self):
        """加载所有字符"""
        if not os.path.exists(self.base_path):
            print(f"[PixelFont] Path not found: {self.base_path}")
            return
            
        for filename in os.listdir(self.base_path):
            if filename.endswith('.png'):
                char_name = filename.replace('.png', '')
                # 映射文件名到字符
                char = self._filename_to_char(char_name)
                if char:
                    try:
                        filepath = os.path.join(self.base_path, filename)
                        img = pygame.image.load(filepath).convert_alpha()
                        
                        # 缩放
                        if self.scale != 1.0:
                            w = int(img.get_width() * self.scale)
                            h = int(img.get_height() * self.scale)
                            img = pygame.transform.scale(img, (w, h))
                        
                        self.chars[char] = img
                        
                        # 记录字符尺寸
                        if self.char_width == 0:
                            self.char_width = img.get_width()
                            self.char_height = img.get_height()
                            
                    except Exception as e:
                        print(f"[PixelFont] Failed to load {filename}: {e}")
                        
        print(f"[PixelFont] Loaded {len(self.chars)} characters")
        
    def _filename_to_char(self, filename):
        """将文件名映射到字符"""
        mapping = {
            'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E',
            'F': 'F', 'G': 'G', 'H': 'H', 'I': 'I', 'J': 'J',
            'K': 'K', 'L': 'L', 'M': 'M', 'N': 'N', 'O': 'O',
            'P': 'P', 'Q': 'Q', 'R': 'R', 'S': 'S', 'T': 'T',
            'U': 'U', 'V': 'V', 'W': 'W', 'X': 'X', 'Y': 'Y', 'Z': 'Z',
            '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
            '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',
            'At_Sign': '@',
            'Backslash_Sign': '\\',
            'Colon': ':',
            'Comma': ',',
            'Dollar_Sign': '$',
            'Dot': '.',
            'Equals_Sign': '=',
            'Exclamation_Mark': '!',
            'Forward_Sign': '/',
            'Left_Curly_Bracket': '{',
            'Left_Parenthesis': '(',
            'Left_Square_Bracket': '[',
            'Minus_Sign': '-',
            'Multiplier_Sign': '*',
            'Number_Sign': '#',
            'Percent_Sign': '%',
            'Plus_Sign': '+',
            'Question_Mark': '?',
            'Quotation_Mark_1': '"',
            'Quotation_Mark_2': "'",
            'Right_Curly_Bracket': '}',
            'Right_Parenthesis': ')',
            'Right_Square_Bracket': ']',
            'Semicolon': ';',
            'Star_and_Multiplier': '*',
            'Vertical_Line': '|',
        }
        return mapping.get(filename)
        
    def render(self, text, color=None):
        """
        渲染文字
        :param text: 要渲染的字符串
        :param color: 可选的颜色覆盖（tint）
        :return: Surface 或 None
        """
        if not self.chars:
            return None
            
        # 计算总宽度
        total_width = 0
        max_height = 0
        valid_chars = []
        
        for char in text.upper():
            if char in self.chars:
                img = self.chars[char]
                total_width += img.get_width() + 2  # 2像素间距
                max_height = max(max_height, img.get_height())
                valid_chars.append(img)
            elif char == ' ':
                total_width += self.char_width // 3  # 空格宽度
                valid_chars.append(None)
                
        if not valid_chars:
            return None
            
        # 创建surface
        surface = pygame.Surface((total_width, max_height), pygame.SRCALPHA)
        
        # 绘制字符
        x = 0
        for img in valid_chars:
            if img:
                y = (max_height - img.get_height()) // 2
                
                # 如果指定了颜色，应用tint
                if color:
                    tinted = img.copy()
                    # 创建颜色覆盖层
                    overlay = pygame.Surface(img.get_size(), pygame.SRCALPHA)
                    overlay.fill(color)
                    # 使用multiply混合模式
                    tinted.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                    surface.blit(tinted, (x, y))
                else:
                    surface.blit(img, (x, y))
                    
                x += img.get_width() + 4  # 字间距
            else:
                x += self.char_width // 2
                
        return surface
        
    def get_rect(self, text):
        """获取文字矩形尺寸"""
        surface = self.render(text)
        if surface:
            return surface.get_rect()
        return pygame.Rect(0, 0, 0, 0)


# 全局字体实例
_pixel_font = None

def get_pixel_font(scale=2.0):
    """获取像素字体实例"""
    global _pixel_font
    if _pixel_font is None:
        _pixel_font = PixelFont(scale=scale)
    return _pixel_font
