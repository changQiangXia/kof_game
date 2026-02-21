"""
视觉特效系统 - 打击特效、必杀技特效等
"""

import pygame
import math
import random
from config import WHITE, YELLOW, RED, ORANGE, BLUE
from engine.pixel_effect_loader import PixelEffectLoader, PixelEffect


class Effect:
    """特效基类"""
    def __init__(self, x, y, duration):
        self.x = x
        self.y = y
        self.duration = duration
        self.frame = 0
        self.active = True
        
    def update(self):
        """更新特效"""
        self.frame += 1
        if self.frame >= self.duration:
            self.active = False
            
    def draw(self, screen):
        """绘制特效"""
        pass
        
    def is_finished(self):
        """检查是否结束"""
        return not self.active


class HitEffect(Effect):
    """打击特效"""
    def __init__(self, x, y, hit_type='light'):
        super().__init__(x, y, 10)
        self.hit_type = hit_type
        self.particles = []
        
        # 创建粒子
        num_particles = 8 if hit_type == 'light' else 15
        for _ in range(num_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 8)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'size': random.randint(3, 8),
                'life': random.randint(5, 15)
            })
            
    def update(self):
        super().update()
        
        # 更新粒子
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            p['size'] = max(1, p['size'] - 0.3)
            
    def draw(self, screen):
        """绘制打击特效"""
        # 闪光
        flash_size = 30 - self.frame * 2
        if flash_size > 0:
            color = WHITE if self.frame < 3 else YELLOW
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), flash_size)
            
        # 粒子
        for p in self.particles:
            if p['life'] > 0:
                color = WHITE if p['life'] > 10 else (YELLOW if p['life'] > 5 else ORANGE)
                pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), int(p['size']))


class BlockEffect(Effect):
    """防御特效"""
    def __init__(self, x, y):
        super().__init__(x, y, 15)
        
    def draw(self, screen):
        """绘制防御特效"""
        # 防御盾效果
        alpha = 255 - (self.frame * 15)
        size = 40 + self.frame * 2
        
        # 绘制多个圆圈
        for i in range(3):
            offset = i * 10
            color_val = min(255, 100 + i * 50)
            pygame.draw.circle(screen, (color_val, color_val, 255), 
                             (int(self.x), int(self.y)), size - offset, 2)


class ParryEffect(Effect):
    """弹反特效"""
    def __init__(self, x, y):
        super().__init__(x, y, 40)
        self.particles = []
        
        # 创建闪光粒子
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(5, 15)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'size': random.randint(5, 12),
                'life': random.randint(20, 35),
                'color': random.choice([WHITE, YELLOW, (200, 200, 255), (150, 220, 255)])
            })
            
    def update(self):
        super().update()
        
        # 更新粒子
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            p['size'] = max(1, p['size'] - 0.2)
            
    def draw(self, screen):
        """绘制弹反特效"""
        # 中心强烈闪光
        flash_size = 60 - self.frame * 1.5
        if flash_size > 0:
            # 多层闪光
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), int(flash_size))
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), int(flash_size * 0.7))
            pygame.draw.circle(screen, (100, 200, 255), (int(self.x), int(self.y)), int(flash_size * 0.4))
        
        # 冲击波圆环
        ring_size = 30 + self.frame * 8
        ring_alpha = max(0, 255 - self.frame * 10)
        if ring_alpha > 0:
            pygame.draw.circle(screen, (200, 220, 255), (int(self.x), int(self.y)), int(ring_size), 3)
            pygame.draw.circle(screen, (150, 200, 255), (int(self.x), int(self.y)), int(ring_size * 0.7), 2)
        
        # 粒子
        for p in self.particles:
            if p['life'] > 0:
                pygame.draw.circle(screen, p['color'], (int(p['x']), int(p['y'])), int(p['size']))
        
        # "PARRY!" 文字效果
        if self.frame < 20:
            font = pygame.font.SysFont(None, int(40 + self.frame * 2))
            text = font.render("PARRY!", True, (100, 200, 255))
            text_rect = text.get_rect(center=(int(self.x), int(self.y - 60)))
            screen.blit(text, text_rect)


class KnockdownEffect(Effect):
    """击倒特效"""
    def __init__(self, x, y):
        super().__init__(x, y, 30)
        self.shake_amount = 10
        
    def draw(self, screen):
        """绘制击倒特效"""
        # 地面震动效果
        shake_x = random.randint(-self.shake_amount, self.shake_amount)
        shake_y = random.randint(-self.shake_amount // 2, self.shake_amount // 2)
        
        # 尘土效果
        dust_alpha = 255 - (self.frame * 8)
        for i in range(5):
            x = self.x + random.randint(-60, 60) + shake_x
            y = self.y + random.randint(-20, 20) + shake_y
            size = random.randint(10, 30)
            pygame.draw.circle(screen, (150, 150, 150), (int(x), int(y)), size)
            
        self.shake_amount = max(0, self.shake_amount - 0.5)


class SpecialEffect(Effect):
    """必杀技特效基类"""
    def __init__(self, x, y, duration=60):
        super().__init__(x, y, duration)


class FireballEffect(SpecialEffect):
    """火球特效"""
    def __init__(self, x, y, facing_right):
        super().__init__(x, y, 120)
        self.facing_right = facing_right
        self.speed = 8
        self.radius = 25
        
    def update(self):
        super().update()
        # 移动火球
        self.x += self.speed if self.facing_right else -self.speed
        
    def draw(self, screen):
        """绘制火球"""
        # 火球主体
        colors = [(255, 100, 0), (255, 150, 0), (255, 200, 50), (255, 255, 100)]
        for i, color in enumerate(colors):
            r = self.radius - i * 5
            if r > 0:
                pygame.draw.circle(screen, color, (int(self.x), int(self.y)), r)
                
        # 火焰尾迹
        for i in range(5):
            offset_x = (-i * 10) if self.facing_right else (i * 10)
            trail_x = self.x + offset_x
            size = self.radius - i * 3
            alpha = 255 - i * 40
            if size > 0:
                color = (255, 150 - i * 20, 0)
                pygame.draw.circle(screen, color, (int(trail_x), int(self.y)), int(size))


class UppercutEffect(SpecialEffect):
    """升龙拳特效"""
    def __init__(self, x, y):
        super().__init__(x, y, 40)
        self.trail_points = []
        
    def update(self):
        super().update()
        # 记录轨迹点
        self.trail_points.append((self.x, self.y))
        if len(self.trail_points) > 10:
            self.trail_points.pop(0)
            
        # 上升效果
        self.y -= 5
        
    def draw(self, screen):
        """绘制升龙特效"""
        # 绘制轨迹
        for i, (tx, ty) in enumerate(self.trail_points):
            size = (i + 1) * 3
            alpha = (i + 1) * 25
            color = (255, 200 - i * 15, 0)
            pygame.draw.circle(screen, color, (int(tx), int(ty)), size)
            
        # 核心闪光
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 20)
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 15)


class SuperMoveEffect(Effect):
    """超必杀技特效 - 屏幕闪烁等"""
    def __init__(self):
        super().__init__(0, 0, 120)
        self.flash_frames = [0, 10, 20, 30, 40, 50, 60, 70, 80]
        
    def draw(self, screen):
        """绘制超必杀背景"""
        # 屏幕闪烁
        if self.frame in self.flash_frames:
            flash_surface = pygame.Surface((screen.get_width(), screen.get_height()))
            flash_surface.fill(WHITE)
            flash_surface.set_alpha(150)
            screen.blit(flash_surface, (0, 0))
            
        # 背景变暗
        if self.frame > 10:
            dark_surface = pygame.Surface((screen.get_width(), screen.get_height()))
            dark_surface.fill((0, 0, 50))
            alpha = min(150, self.frame * 2)
            dark_surface.set_alpha(alpha)
            screen.blit(dark_surface, (0, 0))


class ParticleSystem:
    """粒子系统"""
    def __init__(self):
        self.particles = []
        
    def add_particle(self, x, y, vx, vy, color, size, life):
        """添加粒子"""
        self.particles.append({
            'x': x, 'y': y,
            'vx': vx, 'vy': vy,
            'color': color,
            'size': size,
            'life': life,
            'max_life': life
        })
        
    def update(self):
        """更新所有粒子"""
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.3  # 重力
            p['life'] -= 1
            
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def draw(self, screen):
        """绘制所有粒子"""
        for p in self.particles:
            # 根据生命值调整透明度
            alpha = int(255 * (p['life'] / p['max_life']))
            size = max(1, p['size'] * (p['life'] / p['max_life']))
            
            color = p['color']
            pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), int(size))
            
    def burst(self, x, y, count=20, color=None, speed=5):
        """爆发效果"""
        if color is None:
            color = YELLOW
            
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            v = random.uniform(2, speed)
            vx = math.cos(angle) * v
            vy = math.sin(angle) * v
            size = random.randint(3, 8)
            life = random.randint(20, 40)
            
            self.add_particle(x, y, vx, vy, color, size, life)


class WarningMarkerEffect(Effect):
    """预警标记特效（闪电前兆）"""
    def __init__(self, x, y):
        super().__init__(x, y, 20)  # 持续约0.33秒
        self.x = x
        self.y = y
        
    def draw(self, screen):
        """绘制预警标记"""
        if not self.active:
            return
            
        # 闪烁效果
        flash = (self.frame // 3) % 2 == 0
        
        # 预警标记（红色三角+感叹号）
        color = (255, 50, 50) if flash else (255, 150, 150)
        
        # 三角形
        triangle_size = 25
        points = [
            (self.x, self.y - triangle_size),
            (self.x - triangle_size // 2, self.y),
            (self.x + triangle_size // 2, self.y)
        ]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, (255, 200, 200), points, 2)
        
        # 感叹号
        font = pygame.font.SysFont(None, 30, bold=True)
        text = font.render("!", True, WHITE)
        text_rect = text.get_rect(center=(self.x, self.y - 8))
        screen.blit(text, text_rect)
        
        # 下落指示线
        if flash:
            pygame.draw.line(screen, (255, 100, 100), 
                           (self.x, self.y), (self.x, self.y + 100), 3)


class LightningStrikeEffect(Effect):
    """闪电攻击特效（3格技能）"""
    def __init__(self, x, y):
        super().__init__(x, y, 45)
        self.bolts = []
        # 生成多道闪电
        for _ in range(5):
            bolt = []
            bx = x + random.randint(-60, 60)
            for i in range(10):
                bx += random.randint(-20, 20)
                by = y - 200 + i * 40 + random.randint(-10, 10)
                bolt.append((bx, by))
            self.bolts.append(bolt)
        
    def draw(self, screen):
        """绘制闪电"""
        # 闪光背景
        if self.frame < 10:
            flash = pygame.Surface((200, 400))
            flash.fill((200, 220, 255))
            flash.set_alpha(100 - self.frame * 10)
            screen.blit(flash, (int(self.x - 100), int(self.y - 300)))
        
        # 绘制闪电
        for bolt in self.bolts:
            if len(bolt) > 1:
                # 主闪电（白色）
                points = [(int(p[0]), int(p[1])) for p in bolt]
                pygame.draw.lines(screen, WHITE, False, points, 4)
                # 副闪电（淡蓝）
                pygame.draw.lines(screen, (150, 200, 255), False, points, 2)
        
        # 地面爆点
        if self.frame < 20:
            size = 80 - self.frame * 3
            pygame.draw.circle(screen, (100, 150, 255), (int(self.x), int(self.y)), size, 3)


class FireBombEffect(Effect):
    """火焰爆炸特效（2格技能）"""
    def __init__(self, x, y):
        super().__init__(x, y, 40)
        self.particles = []
        # 创建火焰粒子
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 12)
            self.particles.append({
                'x': x, 'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - random.uniform(2, 5),
                'size': random.randint(10, 25),
                'life': random.randint(20, 40),
                'color': random.choice([(255, 100, 0), (255, 150, 0), (255, 200, 50)])
            })
    
    def update(self):
        super().update()
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.2  # 重力
            p['life'] -= 1
            p['size'] = max(1, p['size'] - 0.4)
    
    def draw(self, screen):
        """绘制火焰爆炸"""
        # 中心爆炸
        if self.frame < 15:
            size = 100 - self.frame * 5
            pygame.draw.circle(screen, (255, 200, 50), (int(self.x), int(self.y)), size)
            pygame.draw.circle(screen, (255, 100, 0), (int(self.x), int(self.y)), int(size * 0.7))
        
        # 火焰粒子
        for p in self.particles:
            if p['life'] > 0:
                pygame.draw.circle(screen, p['color'], (int(p['x']), int(p['y'])), int(p['size']))


class DarkBoltEffect(Effect):
    """暗黑闪电特效（1格技能）"""
    def __init__(self, x, y, facing_right):
        super().__init__(x, y, 25)
        self.facing_right = facing_right
        self.trail = []
        
    def update(self):
        super().update()
        # 记录轨迹
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)
        # 移动
        speed = 15
        if self.facing_right:
            self.x += speed
        else:
            self.x -= speed
    
    def draw(self, screen):
        """绘制暗黑能量弹"""
        # 轨迹
        if len(self.trail) > 1:
            points = [(int(p[0]), int(p[1])) for p in self.trail]
            pygame.draw.lines(screen, (100, 0, 150), False, points, 6)
            pygame.draw.lines(screen, (200, 50, 255), False, points, 3)
        
        # 核心
        pygame.draw.circle(screen, (50, 0, 100), (int(self.x), int(self.y)), 20)
        pygame.draw.circle(screen, (150, 0, 200), (int(self.x), int(self.y)), 15)
        pygame.draw.circle(screen, (255, 100, 255), (int(self.x), int(self.y)), 8)


class SparkProjectileEffect(Effect):
    """火花远程特效（可弹反）"""
    def __init__(self, x, y, facing_right, owner_id):
        super().__init__(x, y, 300)  # 持续5秒或直到命中
        self.facing_right = facing_right
        self.owner_id = owner_id
        self.start_x = x
        self.speed = 8
        self.active = True
        
    def update(self):
        if not self.active:
            return
        super().update()
        # 移动
        if self.facing_right:
            self.x += self.speed
        else:
            self.x -= self.speed
        # 检查最大距离
        if abs(self.x - self.start_x) > 600:
            self.active = False
            
    def draw(self, screen):
        """绘制火花"""
        if not self.active:
            return
        # 火花主体
        pygame.draw.circle(screen, (255, 255, 150), (int(self.x), int(self.y)), 12)
        pygame.draw.circle(screen, (255, 200, 50), (int(self.x), int(self.y)), 8)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 4)
        # 闪烁效果
        if self.frame % 4 < 2:
            pygame.draw.circle(screen, (255, 255, 200), (int(self.x), int(self.y)), 18, 2)


class MovingPixelEffect(Effect):
    """可移动的像素特效（用于飞行道具）"""
    def __init__(self, pixel_effect, facing_right, speed=8):
        # 不调用父类__init__，因为pixel_effect已经处理了大部分
        self.pixel_effect = pixel_effect
        self.facing_right = facing_right
        self.speed = speed
        self.x = pixel_effect.x
        self.y = pixel_effect.y
        self.active = True
        self.frame = 0
        # 这些属性由create方法设置
        self.owner_id = None
        self.start_x = self.x
        self.max_range = 1200
        
    def update(self):
        if not self.active:
            return
        
        # 更新位置
        if self.facing_right:
            self.x += self.speed
        else:
            self.x -= self.speed
        
        # 更新内部pixel_effect位置
        self.pixel_effect.x = self.x
        self.pixel_effect.y = self.y
        self.pixel_effect.update()
        
        # 检查是否结束
        if self.pixel_effect.is_finished() or abs(self.x - self.start_x) > self.max_range:
            self.active = False
            
        self.frame += 1
    
    def draw(self, screen):
        if self.active:
            self.pixel_effect.draw(screen)
    
    def is_finished(self):
        return not self.active


class EffectManager:
    """特效管理器"""
    def __init__(self):
        self.effects = []
        self.particles = ParticleSystem()
        # 加载像素特效
        try:
            self.pixel_effects = PixelEffectLoader()
        except Exception as e:
            print(f"[EffectManager] Failed to load pixel effects: {e}")
            self.pixel_effects = None
        
    def add_effect(self, effect):
        """添加特效"""
        self.effects.append(effect)
        
    def create_hit_effect(self, x, y, hit_type='light'):
        """创建打击特效"""
        self.effects.append(HitEffect(x, y, hit_type))
        self.particles.burst(x, y, count=15, color=ORANGE)
        
    def create_block_effect(self, x, y):
        """创建防御特效"""
        self.effects.append(BlockEffect(x, y))
        
    def create_parry_effect(self, x, y):
        """创建弹反特效"""
        self.effects.append(ParryEffect(x, y))
        # 额外的粒子爆发
        self.particles.burst(x, y, count=25, color=(150, 220, 255), speed=10)
        
    def create_knockdown_effect(self, x, y):
        """创建击倒特效"""
        self.effects.append(KnockdownEffect(x, y))
        self.particles.burst(x, y, count=30, color=(150, 150, 150), speed=8)
        
    def create_fireball(self, x, y, facing_right):
        """创建火球"""
        self.effects.append(FireballEffect(x, y, facing_right))
        
    def create_super_effect(self):
        """创建超必杀背景特效"""
        self.effects.append(SuperMoveEffect())
        
    def create_warning_marker(self, x, y):
        """创建闪电预警标记"""
        self.effects.append(WarningMarkerEffect(x, y))
        
    def create_lightning_strike(self, x, y):
        """创建闪电攻击特效（使用像素动画）"""
        if self.pixel_effects and 'lightning' in self.pixel_effects.animations:
            anim = self.pixel_effects.get_animation('lightning')
            self.effects.append(PixelEffect(anim, x, y, facing_right=True))
        else:
            # 备用：使用程序化特效
            self.effects.append(LightningStrikeEffect(x, y))
        self.particles.burst(x, y, count=40, color=(150, 200, 255), speed=12)
        
    def create_fire_bomb(self, x, y):
        """创建火焰爆炸特效（使用像素动画）"""
        if self.pixel_effects and 'firebomb' in self.pixel_effects.animations:
            anim = self.pixel_effects.get_animation('firebomb')
            self.effects.append(PixelEffect(anim, x, y, facing_right=True))
        else:
            self.effects.append(FireBombEffect(x, y))
        
    def create_dark_bolt(self, x, y, facing_right):
        """创建暗黑闪电特效（使用像素动画）"""
        if self.pixel_effects and 'darkbolt' in self.pixel_effects.animations:
            anim = self.pixel_effects.get_animation('darkbolt')
            # 创建带移动的像素特效
            effect = PixelEffect(anim, x, y, facing_right)
            # 包装成可移动的特效
            self.effects.append(MovingPixelEffect(effect, facing_right, speed=12))
        else:
            self.effects.append(DarkBoltEffect(x, y, facing_right))
        
    def create_spark_projectile(self, x, y, facing_right, owner_id):
        """创建火花远程特效（使用像素动画）"""
        if self.pixel_effects and 'spark' in self.pixel_effects.animations:
            anim = self.pixel_effects.get_animation('spark')
            effect = PixelEffect(anim, x, y, facing_right)
            moving_effect = MovingPixelEffect(effect, facing_right, speed=8)
            moving_effect.owner_id = owner_id
            moving_effect.start_x = x
            moving_effect.max_range = 1200
            self.effects.append(moving_effect)
            return moving_effect
        else:
            effect = SparkProjectileEffect(x, y, facing_right, owner_id)
            self.effects.append(effect)
            return effect
        
    def update(self):
        """更新所有特效"""
        for effect in self.effects[:]:
            effect.update()
            if effect.is_finished():
                self.effects.remove(effect)
                
        self.particles.update()
        
    def draw(self, screen):
        """绘制所有特效"""
        # 先绘制背景特效
        for effect in self.effects:
            if isinstance(effect, SuperMoveEffect):
                effect.draw(screen)
                
        # 绘制粒子
        self.particles.draw(screen)
        
        # 绘制其他特效
        for effect in self.effects:
            if not isinstance(effect, SuperMoveEffect):
                effect.draw(screen)
                
    def clear(self):
        """清除所有特效"""
        self.effects = []
        self.particles.particles = []
