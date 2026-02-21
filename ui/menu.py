"""
菜单系统
"""

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, YELLOW, RED, BLUE
from engine.font_manager import FontManager, render_text


class Button:
    """按钮"""
    def __init__(self, x, y, width, height, text, font_size=36):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font_size = font_size
        self.is_hovered = False
        self.is_selected = False
        
    def draw(self, screen):
        """绘制按钮"""
        # 背景颜色
        if self.is_selected:
            bg_color = YELLOW
            text_color = BLACK
        elif self.is_hovered:
            bg_color = (100, 100, 150)
            text_color = WHITE
        else:
            bg_color = (50, 50, 80)
            text_color = WHITE
            
        pygame.draw.rect(screen, bg_color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        # 文字（使用系统字体保证可读性）
        font = pygame.font.SysFont(None, self.font_size)
        text_surface = font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def check_hover(self, mouse_pos):
        """检查鼠标悬停"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered
        
    def check_click(self, mouse_pos, mouse_pressed):
        """检查点击"""
        return self.rect.collidepoint(mouse_pos) and mouse_pressed[0]


class Menu:
    """菜单基类"""
    def __init__(self, background_path=None):
        self.buttons = []
        self.selected_index = 0
        self.background = None
        
        # 加载背景图片
        if background_path:
            try:
                self.background = pygame.image.load(background_path).convert()
                # 缩放到屏幕大小
                self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            except Exception as e:
                print(f"[Menu] Failed to load background: {e}")
                self.background = None
        
    def draw_title(self, screen, title):
        """绘制标题"""
        text = FontManager().render(title, size=48, color=YELLOW)
        if text:
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 100))
            screen.blit(text, text_rect)
        
    def update(self):
        """更新菜单"""
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        for i, button in enumerate(self.buttons):
            button.check_hover(mouse_pos)
            button.is_selected = (i == self.selected_index)
            
            if button.check_click(mouse_pos, mouse_pressed):
                return i
                
        # 键盘导航
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.selected_index = (self.selected_index - 1) % len(self.buttons)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.selected_index = (self.selected_index + 1) % len(self.buttons)
        elif keys[pygame.K_RETURN] or keys[pygame.K_SPACE]:
            return self.selected_index
            
        return None
        
    def draw(self, screen):
        """绘制菜单"""
        # 背景
        if self.background:
            screen.blit(self.background, (0, 0))
            # 添加半透明遮罩，让文字更清晰
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(100)  # 半透明黑色
            screen.blit(overlay, (0, 0))
        else:
            screen.fill((20, 20, 40))
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(screen)


class MainMenu(Menu):
    """主菜单"""
    def __init__(self):
        # 使用 cover.png 作为背景
        super().__init__("assets/background/Snowy-mountains-parallax-background-v1/cover.png")
        
        button_width = 300
        button_height = 60
        start_y = 300  # 稍微下移，给标题留空间
        gap = 80
        
        self.buttons = [
            Button(SCREEN_WIDTH//2 - button_width//2, start_y, 
                  button_width, button_height, "1P vs 2P"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap, 
                  button_width, button_height, "1P vs CPU"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap * 2, 
                  button_width, button_height, "TUTORIAL"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap * 3, 
                  button_width, button_height, "EXIT"),
        ]
        
    def draw(self, screen):
        """绘制主菜单"""
        super().draw(screen)
        
        # 绘制带描边的标题，更清晰
        title_text = "KOF STYLE FIGHTER"
        title_font = pygame.font.SysFont(None, 72, bold=True)
        
        # 黑色描边
        for dx, dy in [(-2,-2), (2,-2), (-2,2), (2,2), (-2,0), (2,0), (0,-2), (0,2)]:
            outline = title_font.render(title_text, True, (0, 0, 0))
            screen.blit(outline, (SCREEN_WIDTH//2 - outline.get_width()//2 + dx, 150 + dy))
        
        # 金色主标题
        title = title_font.render(title_text, True, (255, 215, 0))  # 金色
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        # 绘制说明
        font = pygame.font.SysFont(None, 24)
        help_text = "Use ARROW KEYS or WASD to navigate, ENTER to select"
        # 文字描边
        for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1)]:
            outline = font.render(help_text, True, (0, 0, 0))
            screen.blit(outline, (SCREEN_WIDTH//2 - outline.get_width()//2 + dx, SCREEN_HEIGHT - 50 + dy))
        text = font.render(help_text, True, GRAY)
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT - 50))


class PauseMenu(Menu):
    """暂停菜单"""
    def __init__(self):
        super().__init__()
        
        button_width = 250
        button_height = 50
        start_y = 280
        gap = 70
        
        self.buttons = [
            Button(SCREEN_WIDTH//2 - button_width//2, start_y, 
                  button_width, button_height, "RESUME"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap, 
                  button_width, button_height, "RESTART"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap * 2, 
                  button_width, button_height, "MAIN MENU"),
        ]
        
    def draw(self, screen):
        """绘制暂停菜单"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        self.draw_title(screen, "PAUSED")
        
        for button in self.buttons:
            button.draw(screen)


class GameOverMenu(Menu):
    """游戏结束菜单"""
    def __init__(self):
        # 使用 cover.png 作为背景
        super().__init__("assets/background/Snowy-mountains-parallax-background-v1/cover.png")
        
        button_width = 250
        button_height = 50
        start_y = 380
        gap = 70
        
        self.buttons = [
            Button(SCREEN_WIDTH//2 - button_width//2, start_y, 
                  button_width, button_height, "REMATCH"),
            Button(SCREEN_WIDTH//2 - button_width//2, start_y + gap, 
                  button_width, button_height, "MAIN MENU"),
        ]
        
        self.winner_text = ""
        
    def set_winner(self, player_num, is_perfect=False):
        """设置胜利者"""
        if is_perfect:
            self.winner_text = f"PLAYER {player_num} WINS - PERFECT!"
        else:
            self.winner_text = f"PLAYER {player_num} WINS!"
            
    def draw(self, screen):
        """绘制游戏结束菜单"""
        # 绘制背景（通过父类）
        if self.background:
            screen.blit(self.background, (0, 0))
            # 半透明遮罩
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(120)
            screen.blit(overlay, (0, 0))
        else:
            screen.fill((20, 20, 40))
        
        # 胜利者文字带描边
        font = pygame.font.SysFont(None, 64, bold=True)
        # 黑色描边
        for dx, dy in [(-2,-2), (2,-2), (-2,2), (2,2), (-2,0), (2,0), (0,-2), (0,2)]:
            outline = font.render(self.winner_text, True, (0, 0, 0))
            screen.blit(outline, (SCREEN_WIDTH//2 - outline.get_width()//2 + dx, 200 + dy))
        # 金色主文字
        text = font.render(self.winner_text, True, YELLOW)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(text, text_rect)
        
        for button in self.buttons:
            button.draw(screen)


class CharacterSelectMenu(Menu):
    """角色选择菜单"""
    def __init__(self):
        super().__init__()
        self.p1_selection = 0
        self.p2_selection = 1
        
        # 可用的角色列表
        self.characters = [
            {"name": "RYU", "color": (255, 100, 100)},
            {"name": "KEN", "color": (255, 150, 50)},
            {"name": "CHUN", "color": (100, 150, 255)},
            {"name": "GUILE", "color": (100, 200, 100)},
        ]
        
    def draw(self, screen):
        """绘制角色选择"""
        screen.fill((30, 30, 50))
        
        self.draw_title(screen, "SELECT CHARACTER")
        
        # 绘制角色选择框
        box_size = 120
        gap = 40
        start_x = SCREEN_WIDTH // 2 - (len(self.characters) * (box_size + gap)) // 2
        y = 300
        
        for i, char in enumerate(self.characters):
            x = start_x + i * (box_size + gap)
            rect = pygame.Rect(x, y, box_size, box_size)
            
            # 背景
            if i == self.p1_selection:
                bg_color = (255, 255, 0)  # 黄色 - 玩家1选择
                border_width = 4
            elif i == self.p2_selection:
                bg_color = (255, 0, 0)    # 红色 - 玩家2选择
                border_width = 4
            else:
                bg_color = char["color"]
                border_width = 2
                
            pygame.draw.rect(screen, bg_color, rect)
            pygame.draw.rect(screen, WHITE, rect, border_width)
            
            # 角色名
            font = pygame.font.SysFont(None, 24)
            text = font.render(char["name"], True, WHITE)
            text_rect = text.get_rect(center=(x + box_size//2, y + box_size + 20))
            screen.blit(text, text_rect)
            
        # 提示
        font = pygame.font.SysFont(None, 28)
        hint = font.render("Press ENTER to confirm", True, GRAY)
        screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT - 100))
        
    def update(self):
        """更新选择"""
        keys = pygame.key.get_pressed()
        
        # 玩家1选择（A/D）
        if keys[pygame.K_a]:
            self.p1_selection = (self.p1_selection - 1) % len(self.characters)
        elif keys[pygame.K_d]:
            self.p1_selection = (self.p1_selection + 1) % len(self.characters)
            
        # 玩家2选择（左右箭头）
        if keys[pygame.K_LEFT]:
            self.p2_selection = (self.p2_selection - 1) % len(self.characters)
        elif keys[pygame.K_RIGHT]:
            self.p2_selection = (self.p2_selection + 1) % len(self.characters)
            
        if keys[pygame.K_RETURN]:
            return "confirm"
            
        return None
