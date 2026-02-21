"""
HUD（抬头显示）- 血条、计时器、连击显示等
"""

import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    WHITE, BLACK, RED, GREEN, YELLOW, BLUE
)
from engine.font_manager import FontManager


class HealthBar:
    """拳皇风格血条"""
    def __init__(self, x, y, width, height, is_player1=True):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_player1 = is_player1
        
        self.max_health = 1000
        self.current_health = 1000
        self.display_health = 1000
        
    def set_health(self, health, instant=False):
        self.current_health = max(0, health)
        if instant:
            self.display_health = self.current_health
        
    def update(self):
        if self.display_health > self.current_health:
            self.display_health -= 3
            if self.display_health < self.current_health:
                self.display_health = self.current_health
                
    def draw(self, screen):
        """绘制拳皇风格血条（带装饰）"""
        health_percent = self.display_health / self.max_health
        health_width = int(self.width * health_percent)
        
        # === 装饰外框 ===
        # 外装饰框（比血条大一圈）
        deco_margin = 8
        deco_rect = pygame.Rect(
            self.x - deco_margin, 
            self.y - deco_margin - 5, 
            self.width + deco_margin * 2, 
            self.height + deco_margin * 2 + 10
        )
        
        # 装饰框背景（深色）
        pygame.draw.rect(screen, (20, 20, 30), deco_rect, border_radius=8)
        # 装饰框金色边框
        pygame.draw.rect(screen, (180, 140, 60), deco_rect, width=3, border_radius=8)
        # 装饰框内部细边框
        pygame.draw.rect(screen, (100, 80, 40), deco_rect, width=1, border_radius=8)
        
        # 角落装饰（小三角形）
        corner_size = 12
        if self.is_player1:
            # 左上角
            pygame.draw.polygon(screen, (180, 140, 60), [
                (deco_rect.left, deco_rect.top + corner_size),
                (deco_rect.left, deco_rect.top),
                (deco_rect.left + corner_size, deco_rect.top)
            ])
            # 左下角
            pygame.draw.polygon(screen, (180, 140, 60), [
                (deco_rect.left, deco_rect.bottom - corner_size),
                (deco_rect.left, deco_rect.bottom),
                (deco_rect.left + corner_size, deco_rect.bottom)
            ])
        else:
            # 右上角
            pygame.draw.polygon(screen, (180, 140, 60), [
                (deco_rect.right, deco_rect.top + corner_size),
                (deco_rect.right, deco_rect.top),
                (deco_rect.right - corner_size, deco_rect.top)
            ])
            # 右下角
            pygame.draw.polygon(screen, (180, 140, 60), [
                (deco_rect.right, deco_rect.bottom - corner_size),
                (deco_rect.right, deco_rect.bottom),
                (deco_rect.right - corner_size, deco_rect.bottom)
            ])
        
        # === 血条本体 ===
        # 血条背景（黑色）
        pygame.draw.rect(screen, (10, 10, 15), 
                        (self.x, self.y, self.width, self.height), border_radius=2)
        
        # 血条外边框（金色细边）
        pygame.draw.rect(screen, (140, 110, 50), 
                        (self.x-1, self.y-1, self.width+2, self.height+2), width=1, border_radius=2)
        
        # 根据血量计算颜色（渐变）
        if health_percent > 0.5:
            r = int(255 * (1 - health_percent) * 2)
            g = 200
            b = 0
        elif health_percent > 0.25:
            r = 255
            g = int(200 * (health_percent - 0.25) * 4)
            b = 0
        else:
            r = 255
            g = int(100 * health_percent * 4)
            b = 0
            
        # 绘制血量
        if self.is_player1:
            if health_width > 0:
                # 血量主体
                pygame.draw.rect(screen, (r, g, b), 
                               (self.x, self.y, health_width, self.height), border_radius=2)
                # 高光效果
                pygame.draw.rect(screen, (min(255, r+60), min(255, g+60), min(255, b+60)), 
                               (self.x, self.y, health_width, self.height//3), border_radius=2)
                # 暗部效果
                pygame.draw.rect(screen, (max(0, r-30), max(0, g-30), max(0, b-30)), 
                               (self.x, self.y + self.height*2//3, health_width, self.height//3), border_radius=2)
        else:
            if health_width > 0:
                start_x = self.x + self.width - health_width
                # 血量主体
                pygame.draw.rect(screen, (r, g, b), 
                               (start_x, self.y, health_width, self.height), border_radius=2)
                # 高光效果
                pygame.draw.rect(screen, (min(255, r+60), min(255, g+60), min(255, b+60)), 
                               (start_x, self.y, health_width, self.height//3), border_radius=2)
                # 暗部效果
                pygame.draw.rect(screen, (max(0, r-30), max(0, g-30), max(0, b-30)), 
                               (start_x, self.y + self.height*2//3, health_width, self.height//3), border_radius=2)
        
        # === 玩家标识 ===
        label = "P1" if self.is_player1 else "P2"
        label_color = (100, 180, 255) if self.is_player1 else (255, 120, 120)
        # 使用带阴影的文字增强可读性
        font = pygame.font.SysFont(None, 20, bold=True)
        # 阴影
        shadow = font.render(label, True, (0, 0, 0))
        label_surface = font.render(label, True, label_color)
        
        if self.is_player1:
            screen.blit(shadow, (deco_rect.left - 24, deco_rect.centery - 7))
            screen.blit(label_surface, (deco_rect.left - 25, deco_rect.centery - 8))
        else:
            # P2标签稍微往左移，避免遮挡装饰角
            screen.blit(shadow, (deco_rect.right + 1, deco_rect.centery - 7))
            screen.blit(label_surface, (deco_rect.right, deco_rect.centery - 8))


class MeterBar:
    """能量槽（3格制）"""
    def __init__(self, x, y, width, height, is_player1=True):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_player1 = is_player1
        self.max_meter = 300
        self.current_meter = 0
        self.display_meter = 0
        
    def set_meter(self, meter):
        self.current_meter = max(0, min(self.max_meter, meter))
        
    def update(self):
        # 平滑过渡
        if self.display_meter < self.current_meter:
            self.display_meter += 2
            if self.display_meter > self.current_meter:
                self.display_meter = self.current_meter
        elif self.display_meter > self.current_meter:
            self.display_meter -= 2
            if self.display_meter < self.current_meter:
                self.display_meter = self.current_meter
                
    def draw(self, screen):
        """绘制能量槽"""
        meter_level = self.display_meter / 100  # 0-3格
        
        # 外框
        pygame.draw.rect(screen, (60, 60, 80), 
                        (self.x - 2, self.y - 2, self.width + 4, self.height + 4), border_radius=4)
        
        # 背景
        pygame.draw.rect(screen, (20, 20, 30), 
                        (self.x, self.y, self.width, self.height), border_radius=3)
        
        # 绘制3格能量
        cell_width = self.width // 3
        colors = [(100, 100, 100), (150, 200, 255), (100, 150, 255), (200, 100, 255)]  # 灰、蓝、紫、粉
        
        for i in range(3):
            cell_x = self.x + i * cell_width
            # 判断这一格是否填满
            if self.display_meter >= (i + 1) * 100:
                # 满格
                color = colors[i + 1]
                pygame.draw.rect(screen, color, 
                               (cell_x + 1, self.y + 1, cell_width - 2, self.height - 2), border_radius=2)
                # 高光
                highlight_color = tuple(min(255, c + 50) for c in color)
                pygame.draw.rect(screen, highlight_color, 
                               (cell_x + 1, self.y + 1, cell_width - 2, self.height // 2), border_radius=2)
            elif self.display_meter > i * 100:
                # 部分填充
                partial = (self.display_meter - i * 100) / 100
                fill_width = int((cell_width - 2) * partial)
                if fill_width > 0:
                    color = colors[i + 1]
                    pygame.draw.rect(screen, color, 
                                   (cell_x + 1, self.y + 1, fill_width, self.height - 2), border_radius=2)
            else:
                # 空格（灰色边框）
                pygame.draw.rect(screen, (50, 50, 60), 
                               (cell_x + 1, self.y + 1, cell_width - 2, self.height - 2), border_radius=2)
        
        # 分割线
        for i in range(1, 3):
            x = self.x + i * cell_width
            pygame.draw.line(screen, (30, 30, 40), (x, self.y), (x, self.y + self.height), 2)


class Timer:
    """拳皇风格倒计时"""
    def __init__(self, x, y, size=70):
        self.x = x
        self.y = y
        self.size = size
        self.time = 60
        self.frame_count = 0
        self.is_running = False
        self.flash_timer = 0
        
    def start(self):
        self.is_running = True
        
    def stop(self):
        self.is_running = False
        
    def reset(self):
        self.time = 60
        self.frame_count = 0
        
    def update(self):
        if not self.is_running:
            return
        self.frame_count += 1
        if self.frame_count >= 60:
            self.time -= 1
            self.frame_count = 0
        if self.time <= 0:
            self.time = 0
            self.is_running = False
        # 闪烁计时
        if self.time <= 10:
            self.flash_timer += 1
            
    def is_time_up(self):
        return self.time <= 0
        
    def draw(self, screen):
        """绘制拳皇风格计时器"""
        # 外框（金色）
        box_width = 80
        box_height = 60
        box_x = self.x - box_width // 2
        box_y = self.y - box_height // 2
        
        # 背景框
        pygame.draw.rect(screen, (40, 30, 20), 
                        (box_x, box_y, box_width, box_height), border_radius=8)
        pygame.draw.rect(screen, (180, 140, 60), 
                        (box_x, box_y, box_width, box_height), width=3, border_radius=8)
        
        # 数字
        # 最后10秒闪烁红色
        if self.time <= 10:
            flash = (self.flash_timer // 10) % 2 == 0
            color = (255, 50, 50) if flash else (255, 200, 200)
        else:
            color = (255, 255, 255)
        
        font = pygame.font.SysFont(None, self.size, bold=True)
        text = font.render(str(self.time), True, color)
        text_rect = text.get_rect(center=(self.x, self.y))
        screen.blit(text, text_rect)


class ComboDisplay:
    """连击显示"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.combo_count = 0
        self.display_time = 0
        self.max_display_time = 90  # 显示1.5秒
        self.scale = 1.0
        
    def show_combo(self, count):
        """显示连击"""
        if count > 1:
            self.combo_count = count
            self.display_time = self.max_display_time
            self.scale = 1.5  # 放大效果
            
    def update(self):
        """更新"""
        if self.display_time > 0:
            self.display_time -= 1
            # 逐渐缩小
            if self.scale > 1.0:
                self.scale -= 0.02
                
    def draw(self, screen):
        """绘制连击数"""
        if self.display_time <= 0 or self.combo_count < 2:
            return
            
        font = pygame.font.SysFont(None, int(48 * self.scale))
        text = font.render(f"{self.combo_count} HIT!", True, YELLOW)
        text_rect = text.get_rect(center=(self.x, self.y))
        screen.blit(text, text_rect)


class RoundDisplay:
    """回合显示"""
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.message = ""
        self.display_time = 0
        self.font_size = 80
        
    def show_fight(self):
        """显示 FIGHT!"""
        self.message = "FIGHT!"
        self.display_time = 60
        self.font_size = 100
        
    def show_ko(self):
        """显示 K.O."""
        self.message = "K.O.!"
        self.display_time = 120
        self.font_size = 120
        
    def show_perfect(self):
        """显示 PERFECT"""
        self.message = "PERFECT!"
        self.display_time = 120
        self.font_size = 100
        
    def show_round_start(self, round_num):
        """显示回合开始"""
        self.message = f"ROUND {round_num}"
        self.display_time = 90
        self.font_size = 80
        
    def show_winner(self, player_num):
        """显示胜利者"""
        self.message = f"PLAYER {player_num} WINS!"
        self.display_time = 180
        self.font_size = 80
        
    def update(self):
        """更新"""
        if self.display_time > 0:
            self.display_time -= 1
            
    def draw(self, screen):
        """绘制"""
        if self.display_time <= 0:
            return
            
        # 闪烁效果
        alpha = 255
        if self.display_time < 30:
            alpha = int(255 * (self.display_time / 30))
            
        font = pygame.font.SysFont(None, self.font_size)
        text = font.render(self.message, True, YELLOW if "FIGHT" in self.message else RED)
        text_rect = text.get_rect(center=(self.x, self.y))
        screen.blit(text, text_rect)


class HUD:
    """HUD管理器"""
    def __init__(self):
        bar_width = 400
        bar_height = 30
        
        # 玩家1血条（左侧）
        self.p1_health = HealthBar(50, 30, bar_width, bar_height, True)
        # 玩家2血条（右侧）
        self.p2_health = HealthBar(SCREEN_WIDTH - 50 - bar_width, 30, bar_width, bar_height, False)
        
        # 能量槽（血条下方）
        meter_width = 300
        meter_height = 12
        self.p1_meter = MeterBar(50 + (bar_width - meter_width) // 2, 68, meter_width, meter_height, True)
        self.p2_meter = MeterBar(SCREEN_WIDTH - 50 - bar_width + (bar_width - meter_width) // 2, 68, meter_width, meter_height, False)
        
        # 计时器（中间）
        self.timer = Timer(SCREEN_WIDTH // 2, 45, 50)
        
        # 连击显示
        self.p1_combo = ComboDisplay(200, 150)
        self.p2_combo = ComboDisplay(SCREEN_WIDTH - 200, 150)
        
        # 回合显示
        self.round_display = RoundDisplay()
        
        # 回合标记
        self.p1_rounds = 0
        self.p2_rounds = 0
        
    def update(self, p1_health, p2_health, p1_combo, p2_combo, p1_meter=0, p2_meter=0):
        """更新HUD"""
        self.p1_health.set_health(p1_health)
        self.p2_health.set_health(p2_health)
        self.p1_meter.set_meter(p1_meter)
        self.p2_meter.set_meter(p2_meter)
        
        self.p1_health.update()
        self.p2_health.update()
        self.p1_meter.update()
        self.p2_meter.update()
        self.timer.update()
        
        self.p1_combo.show_combo(p1_combo)
        self.p2_combo.show_combo(p2_combo)
        
        self.p1_combo.update()
        self.p2_combo.update()
        self.round_display.update()
        
    def draw(self, screen):
        """绘制HUD"""
        self.p1_health.draw(screen)
        self.p2_health.draw(screen)
        self.p1_meter.draw(screen)
        self.p2_meter.draw(screen)
        self.timer.draw(screen)
        self.p1_combo.draw(screen)
        self.p2_combo.draw(screen)
        self.round_display.draw(screen)
        self._draw_rounds(screen)
        
    def _draw_rounds(self, screen):
        """绘制拳皇风格回合标记（小三角形）"""
        # 玩家1的胜场标记（左侧）
        for i in range(self.p1_rounds):
            x = 80 + i * 25
            y = 75
            # 金色三角形
            points = [(x, y), (x-8, y+12), (x+8, y+12)]
            pygame.draw.polygon(screen, (255, 200, 50), points)
            pygame.draw.polygon(screen, (180, 140, 60), points, width=2)
            
        # 玩家2的胜场标记（右侧）
        for i in range(self.p2_rounds):
            x = SCREEN_WIDTH - 80 - i * 25
            y = 75
            points = [(x, y), (x-8, y+12), (x+8, y+12)]
            pygame.draw.polygon(screen, (255, 200, 50), points)
            pygame.draw.polygon(screen, (180, 140, 60), points, width=2)
            
    def add_round_win(self, player):
        """添加回合胜利"""
        if player == 1:
            self.p1_rounds += 1
        else:
            self.p2_rounds += 1
            
    def reset(self):
        """重置"""
        self.p1_health.set_health(1000, instant=True)
        self.p2_health.set_health(1000, instant=True)
        self.timer.reset()
        self.timer.start()
