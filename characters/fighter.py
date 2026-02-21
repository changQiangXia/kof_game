"""
具体格斗家实现 - 包含特殊技和超必杀技
"""

import pygame
from config import FighterState, GRAVITY, GROUND_Y
from characters.base_character import BaseCharacter
from engine.physics import Rectangle
from config import HitboxType


class RyuStyleFighter(BaseCharacter):
    """
    隆/肯风格的格斗家
    拥有：波动拳、升龙拳、旋风脚
    """
    def __init__(self, player_id, x, y, name="Ryu"):
        super().__init__(player_id, x, y, name)
        
        # 特殊属性
        self.special_meter = 0  # 超必杀槽
        self.max_special = 300
        
        # 投射物列表
        self.projectiles = []
        
        # 添加特殊技状态
        self._init_special_states()
        
    def _init_special_states(self):
        """初始化特殊技状态"""
        from engine.state_machine import FighterStateImpl
        
        # 波动拳
        hadoken = FighterStateImpl(
            FighterState.SPECIAL_1, 
            duration=45, 
            can_interrupt=False, 
            is_attack=True
        )
        hadoken.add_hit_frame(15, 30, 80, {'x': 50, 'y': 40, 'w': 40, 'h': 40})
        self.state_machine.register_state(hadoken)
        
        # 升龙拳
        shoryuken = FighterStateImpl(
            FighterState.SPECIAL_2, 
            duration=50, 
            can_interrupt=False, 
            is_attack=True
        )
        shoryuken.add_hit_frame(3, 20, 120, {'x': 30, 'y': -20, 'w': 60, 'h': 100})
        self.state_machine.register_state(shoryuken)
        
        # 超必杀
        ultimate = FighterStateImpl(
            FighterState.ULTIMATE, 
            duration=80, 
            can_interrupt=False, 
            is_attack=True
        )
        ultimate.add_hit_frame(20, 60, 250, {'x': 50, 'y': 30, 'w': 80, 'h': 60})
        self.state_machine.register_state(ultimate)
        
    def update(self, opponent):
        """更新"""
        super().update(opponent)
        
        # 更新投射物
        for proj in self.projectiles[:]:
            proj['x'] += proj['vx']
            proj['life'] -= 1
            
            # 检查与对手的碰撞
            if opponent:
                proj_rect = pygame.Rect(proj['x'] - 20, proj['y'] - 20, 40, 40)
                opp_rect = pygame.Rect(
                    opponent.physics.x, 
                    opponent.physics.y,
                    opponent.physics.width,
                    opponent.physics.height
                )
                
                if proj_rect.colliderect(opp_rect) and not proj['has_hit']:
                    opponent.take_hit(proj['damage'], 'special', False, self)
                    proj['has_hit'] = True
                    
            # 移除过期或已命中的投射物
            if proj['life'] <= 0 or proj['has_hit']:
                self.projectiles.remove(proj)
                
        # 增加超必杀槽
        if self.special_meter < self.max_special:
            self.special_meter += 0.1
            
    def _handle_input(self, opponent):
        """处理输入 - 添加特殊技指令检测"""
        # 先检查是否正在执行特殊技
        current_state = self.state_machine.get_current_state_name()
        if current_state in [FighterState.SPECIAL_1, FighterState.SPECIAL_2, FighterState.ULTIMATE]:
            # 更新特殊技动画
            self._update_special_move()
            return
            
        # 检查超必杀
        if self.input_handler.is_just_pressed('SPECIAL') and self.special_meter >= self.max_special:
            if self.input_handler.check_special_command('hadoken'):
                self._perform_ultimate()
                return
                
        # 检查特殊技
        if self.input_handler.is_just_pressed('SPECIAL'):
            if self.input_handler.check_special_command('hadoken'):
                self._perform_hadoken()
                return
            elif self.input_handler.check_special_command('shoryuken'):
                self._perform_shoryuken()
                return
            elif self.input_handler.check_special_command('tatsumaki'):
                self._perform_tatsumaki()
                return
                
        # 调用父类处理
        super()._handle_input(opponent)
        
    def _perform_hadoken(self):
        """执行波动拳"""
        self.state_machine.change_state(FighterState.SPECIAL_1)
        self.physics.vx = 0
        
        # 创建投射物
        proj_x = self.physics.x + (80 if self.physics.facing_right else -20)
        self.projectiles.append({
            'x': proj_x,
            'y': self.physics.y + 50,
            'vx': 8 if self.physics.facing_right else -8,
            'damage': 80,
            'life': 90,  # 1.5秒
            'has_hit': False,
        })
        
    def _perform_shoryuken(self):
        """执行升龙拳"""
        self.state_machine.change_state(FighterState.SPECIAL_2)
        
        # 升龙拳上升
        self.physics.vy = -12
        self.physics.on_ground = False
        
        # 短暂无敌
        self.is_invincible = True
        self.invincible_timer = 10
        
    def _perform_tatsumaki(self):
        """执行旋风脚"""
        self.state_machine.change_state(FighterState.SPECIAL_1)
        
        # 向前移动
        self.physics.vx = 6 if self.physics.facing_right else -6
        
    def _perform_ultimate(self):
        """执行超必杀"""
        self.state_machine.change_state(FighterState.ULTIMATE)
        self.physics.vx = 0
        self.special_meter = 0  # 消耗能量
        
        # 屏幕冻结效果
        # TODO: 添加超必杀特效
        
    def _update_special_move(self):
        """更新特殊技动画"""
        current_state = self.state_machine.get_current_state_name()
        state_frame = self.state_machine.get_state_frame()
        
        if current_state == FighterState.SPECIAL_2:  # 升龙拳
            # 重力影响
            if not self.physics.on_ground:
                self.physics.vy += GRAVITY
                
                # 水平移动限制
                self.physics.vx *= 0.9
                
        elif current_state == FighterState.SPECIAL_1:  # 波动拳/旋风脚
            if state_frame > 30:
                # 结束特殊技
                self.physics.vx = 0
                
    def draw(self, screen):
        """绘制"""
        super().draw(screen)
        
        # 绘制投射物
        for proj in self.projectiles:
            # 火球效果
            colors = [(255, 100, 0), (255, 150, 0), (255, 200, 50)]
            for i, color in enumerate(colors):
                r = 20 - i * 5
                pygame.draw.circle(screen, color, 
                                 (int(proj['x']), int(proj['y'])), r)
                                 
        # 绘制超必杀槽
        self._draw_special_meter(screen)
        
    def _draw_special_meter(self, screen):
        """绘制超必杀槽"""
        bar_width = 80
        bar_height = 6
        x = self.physics.x
        y = self.physics.y - 35
        
        # 背景
        pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height))
        
        # 能量
        meter_percent = self.special_meter / self.max_special
        meter_width = int(bar_width * meter_percent)
        
        # 满能量时闪烁
        if meter_percent >= 1.0:
            import time
            flash = int((time.time() * 5) % 2)
            color = (255, 255, 0) if flash else (255, 200, 0)
        else:
            color = (100, 200, 255)
            
        pygame.draw.rect(screen, color, (x, y, meter_width, bar_height))
        pygame.draw.rect(screen, WHITE, (x, y, bar_width, bar_height), 1)


class CustomFighter(BaseCharacter):
    """
    自定义格斗家 - 可以通过数据配置
    """
    def __init__(self, player_id, x, y, name="Custom", stats=None, moves=None):
        super().__init__(player_id, x, y, name)
        
        # 应用自定义属性
        if stats:
            self.max_health = stats.get('health', self.max_health)
            self.health = self.max_health
            self.speed = stats.get('speed', self.speed)
            self.jump_force = stats.get('jump_force', self.jump_force)
            
        # 应用自定义招式
        if moves:
            self._apply_custom_moves(moves)
            
    def _apply_custom_moves(self, moves):
        """应用自定义招式数据"""
        from engine.state_machine import FighterStateImpl
        
        for move_name, move_data in moves.items():
            state = FighterStateImpl(
                move_name,
                duration=move_data.get('startup', 5) + move_data.get('active', 5) + move_data.get('recovery', 10),
                can_interrupt=False,
                is_attack=True
            )
            
            # 添加攻击判定帧
            startup = move_data.get('startup', 5)
            active = move_data.get('active', 5)
            state.add_hit_frame(
                startup,
                startup + active,
                move_data.get('damage', 50),
                move_data.get('hitbox', {'x': 50, 'y': 30, 'w': 50, 'h': 50})
            )
            
            self.state_machine.register_state(state)
