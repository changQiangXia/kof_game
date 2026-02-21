"""
角色基类 - 所有格斗家的基础
"""

import pygame
from config import (
    FighterState, AttackType, HitboxType,
    DEFAULT_HEALTH, DEFAULT_SPEED, DEFAULT_JUMP_FORCE,
    GRAVITY, GROUND_Y, INVINCIBLE_FRAMES,
    HIT_STUN_LIGHT, HIT_STUN_MEDIUM, HIT_STUN_HEAVY,
    BLOCK_STUN, COMBO_WINDOW, COMBO_SCALE,
    PARRY_WINDOW, PARRY_DAMAGE, PARRY_KNOCKBACK, PARRY_STUN, PARRY_INVINCIBLE, PARRY_COOLDOWN,
    SKILL_SPARK_METER, SKILL_DARK_BOLT_METER, SKILL_FIRE_BOMB_METER, SKILL_LIGHTNING_METER,
    SKILL_SPARK_DAMAGE, SKILL_DARK_BOLT_DAMAGE, SKILL_FIRE_BOMB_DAMAGE, SKILL_LIGHTNING_DAMAGE,
    SKILL_SPARK_SPEED, SKILL_SPARK_STUN, SKILL_SPARK_RANGE,
    WHITE, BLACK, GREEN, YELLOW, RED, BLUE, GRAY, DARK_GRAY
)
from engine.state_machine import StateMachine, FighterStateImpl
from engine.physics import PhysicsBody, Rectangle
from engine.input_handler import InputHandler
from engine.sprite_loader import CharacterSprites, AnimatedCharacter
from engine.audio_manager import get_audio


class BaseCharacter:
    """格斗家基类"""
    def __init__(self, player_id, x, y, name="Fighter"):
        self.player_id = player_id
        self.name = name
        
        # 基础属性
        self.max_health = DEFAULT_HEALTH
        self.health = DEFAULT_HEALTH
        self.speed = DEFAULT_SPEED
        self.jump_force = DEFAULT_JUMP_FORCE
        
        # 能量槽系统（最大3格）
        self.max_meter = 300  # 每格100，共3格
        self.current_meter = 0
        self.meter_display = 0  # 显示用（平滑过渡）
        
        # 物理体
        self.physics = PhysicsBody(x, y, 80, 120)
        self.physics.facing_right = player_id == 1
        
        # 初始化推挤框
        self.physics.add_hitbox(
            HitboxType.PUSHBOX,
            Rectangle(x + 20, y + 20, 40, 100, HitboxType.PUSHBOX)
        )
        
        # 状态机
        self.state_machine = StateMachine()
        self.state_machine.set_owner(self)
        self._init_states()
        self.state_machine.change_state(FighterState.IDLE)
        
        # 输入处理
        self.input_handler = InputHandler(player_id)
        
        # 战斗相关
        self.is_invincible = False
        self.invincible_timer = 0
        self.is_blocking = False
        self.block_stun_timer = 0
        self.hit_stun_timer = 0
        
        # 弹反（Perfect Parry）相关
        self.is_parrying = False          # 是否处于弹反窗口内
        self.parry_timer = 0              # 弹反窗口计时器
        self.parry_cooldown = 0           # 弹反冷却（防止连续弹反）
        
        # 连招系统
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_damage_scale = 1.0
        
        # 加载精灵图动画
        try:
            sprites = CharacterSprites("Knight Hero")
            self.anim = AnimatedCharacter(sprites, self.physics.facing_right)
            self.use_sprites = True
        except Exception as e:
            print(f"Failed to load sprites: {e}")
            self.use_sprites = False
            self.color = (100, 150, 200) if player_id == 1 else (200, 100, 100)
        
    def _init_states(self):
        """初始化所有状态 - 子类可扩展"""
        # 待机状态
        idle = FighterStateImpl(FighterState.IDLE, can_interrupt=True)
        self.state_machine.register_state(idle)
        
        # 移动状态
        walk_f = FighterStateImpl(FighterState.WALK_FORWARD, can_interrupt=True)
        walk_b = FighterStateImpl(FighterState.WALK_BACK, can_interrupt=True)
        crouch = FighterStateImpl(FighterState.CROUCH, can_interrupt=True)
        self.state_machine.register_state(walk_f)
        self.state_machine.register_state(walk_b)
        self.state_machine.register_state(crouch)
        
        # 跳跃状态
        jump = FighterStateImpl(FighterState.JUMP, duration=40, can_interrupt=False)
        jump_f = FighterStateImpl(FighterState.JUMP_FORWARD, duration=45, can_interrupt=False)
        jump_b = FighterStateImpl(FighterState.JUMP_BACK, duration=45, can_interrupt=False)
        self.state_machine.register_state(jump)
        self.state_machine.register_state(jump_f)
        self.state_machine.register_state(jump_b)
        
        # 基础攻击状态 - 扩大攻击范围，延长判定时间
        lp = FighterStateImpl(FighterState.LIGHT_PUNCH, duration=12, can_interrupt=False, is_attack=True)
        lp.add_hit_frame(3, 8, 30, {'x': 60, 'y': 20, 'w': 80, 'h': 50})
        
        hp = FighterStateImpl(FighterState.HEAVY_PUNCH, duration=30, can_interrupt=False, is_attack=True)
        hp.add_hit_frame(8, 18, 80, {'x': 60, 'y': 10, 'w': 90, 'h': 60})
        
        lk = FighterStateImpl(FighterState.LIGHT_KICK, duration=14, can_interrupt=False, is_attack=True)
        lk.add_hit_frame(4, 10, 40, {'x': 60, 'y': 60, 'w': 90, 'h': 40})
        
        hk = FighterStateImpl(FighterState.HEAVY_KICK, duration=35, can_interrupt=False, is_attack=True)
        hk.add_hit_frame(10, 22, 100, {'x': 50, 'y': 50, 'w': 100, 'h': 60})
        
        self.state_machine.register_state(lp)
        self.state_machine.register_state(hp)
        self.state_machine.register_state(lk)
        self.state_machine.register_state(hk)
        
        # 下蹲攻击
        clp = FighterStateImpl(FighterState.CROUCH_LP, duration=15, can_interrupt=False, is_attack=True)
        clp.add_hit_frame(5, 8, 25, {'x': 50, 'y': 70, 'w': 50, 'h': 30})
        
        chp = FighterStateImpl(FighterState.CROUCH_HP, duration=30, can_interrupt=False, is_attack=True)
        chp.add_hit_frame(10, 15, 70, {'x': 50, 'y': 60, 'w': 60, 'h': 40})
        
        clk = FighterStateImpl(FighterState.CROUCH_LK, duration=18, can_interrupt=False, is_attack=True)
        clk.add_hit_frame(6, 10, 35, {'x': 50, 'y': 90, 'w': 60, 'h': 20})
        
        chk = FighterStateImpl(FighterState.CROUCH_HK, duration=40, can_interrupt=False, is_attack=True)
        chk.add_hit_frame(12, 20, 90, {'x': 50, 'y': 80, 'w': 70, 'h': 30})
        
        self.state_machine.register_state(clp)
        self.state_machine.register_state(chp)
        self.state_machine.register_state(clk)
        self.state_machine.register_state(chk)
        
        # 跳跃攻击（更快的响应）
        jp = FighterStateImpl(FighterState.JUMP_PUNCH, duration=20, can_interrupt=False, is_attack=True)
        jp.add_hit_frame(2, 15, 60, {'x': 50, 'y': 30, 'w': 60, 'h': 40})  # 第2帧就开始攻击
        
        jk = FighterStateImpl(FighterState.JUMP_KICK, duration=20, can_interrupt=False, is_attack=True)
        jk.add_hit_frame(2, 15, 70, {'x': 50, 'y': 60, 'w': 70, 'h': 50})  # 第2帧就开始攻击
        
        self.state_machine.register_state(jp)
        self.state_machine.register_state(jk)
        
        # 受击状态
        hit_stand = FighterStateImpl(FighterState.HIT_STAND, duration=15, can_interrupt=False, is_hit=True)
        hit_crouch = FighterStateImpl(FighterState.HIT_CROUCH, duration=15, can_interrupt=False, is_hit=True)
        hit_air = FighterStateImpl(FighterState.HIT_AIR, duration=30, can_interrupt=False, is_hit=True)
        knockdown = FighterStateImpl(FighterState.KNOCKDOWN, duration=40, can_interrupt=False, is_hit=True)
        ground = FighterStateImpl(FighterState.GROUND, duration=60, can_interrupt=False, is_hit=True)
        
        self.state_machine.register_state(hit_stand)
        self.state_machine.register_state(hit_crouch)
        self.state_machine.register_state(hit_air)
        self.state_machine.register_state(knockdown)
        self.state_machine.register_state(ground)
        
        # 防御状态
        block_stand = FighterStateImpl(FighterState.BLOCK_STAND, can_interrupt=True, is_block=True)
        block_crouch = FighterStateImpl(FighterState.BLOCK_CROUCH, can_interrupt=True, is_block=True)
        
        self.state_machine.register_state(block_stand)
        self.state_machine.register_state(block_crouch)
        
        # 新特殊技能状态
        # 闪电攻击（3格）- 高伤害，召唤落雷
        lightning = FighterStateImpl(FighterState.LIGHTNING_STRIKE, duration=40, can_interrupt=False, is_attack=True)
        self.state_machine.register_state(lightning)
        
        # 火焰爆炸（2格）- 中伤害，范围爆炸
        fire_bomb = FighterStateImpl(FighterState.FIRE_BOMB, duration=35, can_interrupt=False, is_attack=True)
        self.state_machine.register_state(fire_bomb)
        
        # 暗黑闪电（1格）- 低伤害，快速飞行道具
        dark_bolt = FighterStateImpl(FighterState.DARK_BOLT, duration=25, can_interrupt=False, is_attack=True)
        self.state_machine.register_state(dark_bolt)
        
        # 火花（0格）- 极低伤害，远程飞行道具，可被弹反
        spark = FighterStateImpl(FighterState.SPARK_PROJECTILE, duration=20, can_interrupt=False, is_attack=True)
        self.state_machine.register_state(spark)
        
    def update(self, opponent):
        """更新角色状态"""
        # 更新输入
        self.input_handler.update()
        
        # 更新状态机
        self.state_machine.update()
        
        # 处理输入（先处理输入设置速度）
        self._handle_input(opponent)
        
        # 更新物理（再应用速度）
        self._update_physics()
        
        # 更新无敌时间
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
                
        # 更新连招计时器
        if self.combo_count > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.reset_combo()
        
        # 更新弹反窗口计时器
        if self.parry_timer > 0:
            self.parry_timer -= 1
            if self.parry_timer <= 0:
                self.is_parrying = False
        
        # 更新弹反冷却
        if self.parry_cooldown > 0:
            self.parry_cooldown -= 1
                
        # 更新朝向（始终面向对手）
        if opponent:
            self.physics.facing_right = opponent.physics.x > self.physics.x
            
        # 同步朝向到输入处理器
        self.input_handler.facing_right = self.physics.facing_right
            
        # 更新动画
        self._update_animation()
        
        # 更新碰撞框
        self._update_hitboxes()
        
    def _update_physics(self):
        """更新物理"""
        # 应用重力
        if not self.physics.on_ground:
            self.physics.vy += GRAVITY
            
        # 应用速度
        self.physics.move(self.physics.vx, self.physics.vy)
        
        # 地面检测
        if self.physics.y + self.physics.height > GROUND_Y:
            self.physics.y = GROUND_Y - self.physics.height
            self.physics.vy = 0
            self.physics.on_ground = True
            
            # 跳跃落地后回到待机
            current_state = self.state_machine.get_current_state_name()
            if current_state in [FighterState.JUMP, FighterState.JUMP_FORWARD, FighterState.JUMP_BACK]:
                self.return_to_idle()
        else:
            self.physics.on_ground = False
            
        # 边界限制
        if self.physics.x < 0:
            self.physics.x = 0
        if self.physics.x > 1280 - self.physics.width:
            self.physics.x = 1280 - self.physics.width
            
    def _handle_input(self, opponent):
        """处理输入 - 根据当前状态决定行为"""
        if self.hit_stun_timer > 0:
            self.hit_stun_timer -= 1
            return
            
        if self.block_stun_timer > 0:
            self.block_stun_timer -= 1
            return
            
        current_state = self.state_machine.get_current_state_name()
        
        # 获取输入方向（简化处理）
        up = self.input_handler.is_pressed('UP')
        down = self.input_handler.is_pressed('DOWN')
        left = self.input_handler.is_pressed('LEFT')
        right = self.input_handler.is_pressed('RIGHT')
        
        # 根据朝向确定前后
        forward = right if self.physics.facing_right else left
        back = left if self.physics.facing_right else right
        
        # 构建方向字符串
        if up and forward:
            direction = 'up_forward'
        elif up and back:
            direction = 'up_back'
        elif down and forward:
            direction = 'down_forward'
        elif down and back:
            direction = 'down_back'
        elif up:
            direction = 'up'
        elif down:
            direction = 'down'
        elif forward:
            direction = 'forward'
        elif back:
            direction = 'back'
        else:
            direction = 'neutral'
        
        # 检查特殊指令
        if self.input_handler.check_special_command('hadoken'):
            self._perform_special(FighterState.SPECIAL_1)
            return
        
        # 处理技能释放（SKILL键）
        if self.input_handler.is_just_pressed('SKILL'):
            meter_level = self.get_meter_level()
            if meter_level > 0:
                # 消耗能量并释放技能
                self._perform_skill_attack(meter_level)
                return
        
        # 处理新特殊技能
        # 火花（远程，不消耗能量）
        if self.input_handler.is_just_pressed('SKILL_SPARK'):
            self._perform_spark_skill()
            return
        
        # 暗黑闪电（1格能量）
        if self.input_handler.is_just_pressed('SKILL_DARK_BOLT'):
            if self.current_meter >= SKILL_DARK_BOLT_METER:
                self._perform_dark_bolt_skill()
            return
        
        # 火焰爆炸（2格能量）
        if self.input_handler.is_just_pressed('SKILL_FIRE_BOMB'):
            if self.current_meter >= SKILL_FIRE_BOMB_METER:
                self._perform_fire_bomb_skill()
            return
        
        # 闪电攻击（3格能量）
        if self.input_handler.is_just_pressed('SKILL_LIGHTNING'):
            if self.current_meter >= SKILL_LIGHTNING_METER:
                self._perform_lightning_strike_skill()
            return
            
        # 处理攻击输入
        if self.input_handler.is_just_pressed('LIGHT_PUNCH'):
            if 'down' in direction:
                self._perform_attack(FighterState.CROUCH_LP)
            elif not self.physics.on_ground:
                # 空中轻拳 - 强制切换（跳跃状态不可打断，但攻击可以）
                self.state_machine.change_state(FighterState.JUMP_PUNCH, force=True)
                self._update_attack_movement()
            else:
                self._perform_attack(FighterState.LIGHT_PUNCH)
            return
            
        if self.input_handler.is_just_pressed('HEAVY_PUNCH'):
            if 'down' in direction:
                self._perform_attack(FighterState.CROUCH_HP)
            elif not self.physics.on_ground:
                # 空中重拳
                self.state_machine.change_state(FighterState.JUMP_PUNCH, force=True)
                self._update_attack_movement()
            else:
                self._perform_attack(FighterState.HEAVY_PUNCH)
            return
            
        # 空中攻击检测（按住即可，不只是按下的那一帧）
        if not self.physics.on_ground:
            lp = self.input_handler.is_pressed('LIGHT_PUNCH')
            hp = self.input_handler.is_pressed('HEAVY_PUNCH')
            lk = self.input_handler.is_pressed('LIGHT_KICK')
            hk = self.input_handler.is_pressed('HEAVY_KICK')
            if lp or hp:
                print(f"DEBUG P{self.player_id}: Jump punch! lp={lp}, hp={hp}")
                self.state_machine.change_state(FighterState.JUMP_PUNCH, force=True)
                self._update_attack_movement()
                return
            if self.input_handler.is_pressed('LIGHT_KICK') or self.input_handler.is_pressed('HEAVY_KICK'):
                print(f"DEBUG: Jump kick!")
                self.state_machine.change_state(FighterState.JUMP_KICK, force=True)
                self._update_attack_movement()
                return
        
        if self.input_handler.is_just_pressed('LIGHT_KICK'):
            if 'down' in direction:
                self._perform_attack(FighterState.CROUCH_LK)
            else:
                self._perform_attack(FighterState.LIGHT_KICK)
            return
            
        if self.input_handler.is_just_pressed('HEAVY_KICK'):
            if 'down' in direction:
                self._perform_attack(FighterState.CROUCH_HK)
            elif not self.physics.on_ground:
                # 空中重脚
                self.state_machine.change_state(FighterState.JUMP_KICK, force=True)
                self._update_attack_movement()
            else:
                self._perform_attack(FighterState.HEAVY_KICK)
            return
            
        # 处理防御输入（Ctrl键）
        if self.input_handler.is_pressed('BLOCK') and self.physics.on_ground:
            # 检测是否是刚按下防御键（弹反窗口）
            if self.input_handler.is_just_pressed('BLOCK') and self.parry_cooldown <= 0:
                self.is_parrying = True
                self.parry_timer = PARRY_WINDOW
            
            if 'down' in direction:
                # 下蹲防御
                self.is_blocking = True
                self.state_machine.change_state(FighterState.BLOCK_CROUCH)
            else:
                # 站立防御
                self.is_blocking = True
                self.state_machine.change_state(FighterState.BLOCK_STAND)
            self.physics.vx = 0
            return  # 只有实际执行防御时才返回
        else:
            # 松开防御键时重置防御状态和弹反状态
            if self.is_blocking:
                self.is_blocking = False
                self.is_parrying = False
                self.parry_timer = 0
                self.return_to_idle()
            
        # 处理移动输入
        if self.physics.on_ground:
            if 'down' in direction:
                # 下蹲（优先于左右移动）
                self.state_machine.change_state(FighterState.CROUCH)
                self.physics.vx = 0
            elif 'forward' in direction:
                self.state_machine.change_state(FighterState.WALK_FORWARD)
                self.physics.vx = self.speed if self.physics.facing_right else -self.speed
            elif 'back' in direction:
                # 后退不再自动防御
                self.state_machine.change_state(FighterState.WALK_BACK)
                self.physics.vx = -self.speed if self.physics.facing_right else self.speed
            elif 'up' in direction:
                self._perform_jump(direction)
            else:
                # 无方向输入时回到待机（会自动停止移动）
                self.return_to_idle()
        else:
            # 空中可以略微调整位置
            if 'forward' in direction:
                self.physics.vx = self.speed * 0.5 if self.physics.facing_right else -self.speed * 0.5
            elif 'back' in direction:
                self.physics.vx = -self.speed * 0.5 if self.physics.facing_right else self.speed * 0.5
                
    def _perform_jump(self, direction):
        """执行跳跃"""
        self.physics.vy = self.jump_force
        self.physics.on_ground = False
        
        # 播放跳跃音效
        get_audio().play_sfx('jump')
        
        if direction == 'up':
            self.state_machine.change_state(FighterState.JUMP)
            self.physics.vx = 0
        elif direction == 'up_forward':
            self.state_machine.change_state(FighterState.JUMP_FORWARD)
            self.physics.vx = self.speed * 1.5 if self.physics.facing_right else -self.speed * 1.5
        elif direction == 'up_back':
            self.state_machine.change_state(FighterState.JUMP_BACK)
            self.physics.vx = -self.speed * 1.5 if self.physics.facing_right else self.speed * 1.5
            
    def _perform_attack(self, attack_state):
        """执行攻击"""
        self.state_machine.change_state(attack_state)
        self._update_attack_movement()
        
        # 根据攻击类型播放音效
        if 'PUNCH' in attack_state or 'KICK' in attack_state:
            attack_type = 'punch' if 'PUNCH' in attack_state else 'kick'
            get_audio().play_attack(attack_type)
        
    def _update_attack_movement(self):
        """更新攻击时的移动（冲刺效果）"""
        # 攻击时向前冲刺（增加打击感）
        dash_speed = 3
        self.physics.vx = dash_speed if self.physics.facing_right else -dash_speed
        
        # 更新连招
        if self.combo_count > 0:
            self.combo_count += 1
            self.combo_damage_scale = max(0.1, 1.0 - (self.combo_count - 1) * COMBO_SCALE)
        self.combo_timer = COMBO_WINDOW
        
    def _perform_special(self, special_state):
        """执行特殊技"""
        # 子类实现具体特殊技
        pass
        
    def _perform_skill_attack(self, meter_level):
        """执行技能攻击
        :param meter_level: 能量等级（1-3）
        """
        # 消耗能量（每格100）
        cost = meter_level * 100
        if not self.consume_meter(cost):
            return
        
        # 播放技能音效（根据能量等级调整音量）
        volume = 0.8 + meter_level * 0.1  # 1格0.9, 2格1.0, 3格1.1
        get_audio().play_sfx('skill', volume=volume)
        
        # 播放重攻击动画
        self.state_machine.change_state(FighterState.HEAVY_PUNCH, force=True)
        
        # 根据能量等级设置伤害倍率
        damage_multipliers = {1: 1.5, 2: 1.7, 3: 2.0}
        multiplier = damage_multipliers.get(meter_level, 1.5)
        
        # 获取当前攻击状态并修改伤害
        current_state = self.state_machine.current_state
        if current_state and current_state.is_attack:
            # 临时增加伤害（通过修改 hit_frames）
            for hit_frame in current_state.hit_frames:
                original_damage = hit_frame['damage']
                hit_frame['damage'] = int(original_damage * multiplier)
                # 保存原始伤害以便恢复
                hit_frame['_original_damage'] = original_damage
        
        # 攻击时向前冲刺
        dash_speed = 5  # 技能冲刺更快
        self.physics.vx = dash_speed if self.physics.facing_right else -dash_speed
        
        # 更新连招
        if self.combo_count > 0:
            self.combo_count += 1
            self.combo_damage_scale = max(0.1, 1.0 - (self.combo_count - 1) * COMBO_SCALE)
        self.combo_timer = COMBO_WINDOW
        
    def _perform_lightning_strike_skill(self):
        """执行闪电攻击（3格技能）"""
        # 消耗能量
        if not self.consume_meter(SKILL_LIGHTNING_METER):
            return
        
        # 播放技能音效
        get_audio().play_sfx('skill', volume=1.2)
        
        # 进入技能状态
        self.state_machine.change_state(FighterState.LIGHTNING_STRIKE, force=True)
        
        # 播放特效（由game.py处理实际伤害）
        print(f"[SKILL] P{self.player_id} 释放闪电攻击！")
        
    def _perform_fire_bomb_skill(self):
        """执行火焰爆炸（2格技能）"""
        # 消耗能量
        if not self.consume_meter(SKILL_FIRE_BOMB_METER):
            return
        
        # 播放技能音效
        get_audio().play_sfx('skill', volume=1.1)
        
        # 进入技能状态
        self.state_machine.change_state(FighterState.FIRE_BOMB, force=True)
        
        print(f"[SKILL] P{self.player_id} 释放火焰爆炸！")
        
    def _perform_dark_bolt_skill(self):
        """执行暗黑闪电（1格技能）"""
        # 消耗能量
        if not self.consume_meter(SKILL_DARK_BOLT_METER):
            return
        
        # 播放技能音效
        get_audio().play_sfx('skill', volume=1.0)
        
        # 进入技能状态
        self.state_machine.change_state(FighterState.DARK_BOLT, force=True)
        
        print(f"[SKILL] P{self.player_id} 释放暗黑闪电！")
        
    def _perform_spark_skill(self):
        """执行火花远程（0格，可被弹反）"""
        # 不消耗能量
        
        # 播放技能音效（轻量）
        get_audio().play_sfx('skill', volume=0.7)
        
        # 进入技能状态
        self.state_machine.change_state(FighterState.SPARK_PROJECTILE, force=True)
        
        print(f"[SKILL] P{self.player_id} 释放火花！")
        
    def _update_hitboxes(self):
        """更新碰撞框"""
        # 清除旧的攻击框
        self.physics.clear_hitboxes(HitboxType.HURTBOX)
        self.physics.clear_hitboxes(HitboxType.HITBOX)
        
        # 添加受击框
        self.physics.add_hitbox(
            HitboxType.HITBOX,
            Rectangle(
                self.physics.x + 20,
                self.physics.y + 10,
                40,
                100,
                HitboxType.HITBOX
            )
        )
        
        # 检查当前状态的攻击判定
        current_state = self.state_machine.current_state
        if current_state and current_state.is_attack:
            active_hitbox = current_state.get_active_hitbox()
            if active_hitbox:
                hitbox_data = active_hitbox['hitbox']
                # 根据朝向调整攻击框位置
                x_offset = hitbox_data['x'] if self.physics.facing_right else -hitbox_data['w'] - hitbox_data['x'] + self.physics.width
                
                self.physics.add_hitbox(
                    HitboxType.HURTBOX,
                    Rectangle(
                        self.physics.x + x_offset,
                        self.physics.y + hitbox_data['y'],
                        hitbox_data['w'],
                        hitbox_data['h'],
                        HitboxType.HURTBOX
                    )
                )
                
    def take_hit(self, damage, hit_type='light', knockdown=False, attacker=None):
        """受到攻击"""
        if self.is_invincible:
            return False
        
        # 检查是否弹反（Perfect Parry）
        # 条件：处于弹反窗口内 + 正在防御 + 不是击倒攻击
        if self.is_parrying and self.is_blocking and not knockdown and attacker:
            self._execute_parry(attacker)
            return False  # 攻击被弹反，不算命中
            
        # 检查是否在防御
        if self.is_blocking and not knockdown:
            # 防御成功
            self.block_stun_timer = BLOCK_STUN
            self.state_machine.change_state(FighterState.BLOCK_STAND)
            # 播放格挡音效
            get_audio().play_sfx('block')
            return True
            
        # 计算实际伤害（考虑连击递减）
        actual_damage = int(damage * (attacker.combo_damage_scale if attacker else 1.0))
        
        # 播放受击音效（根据伤害强度）
        screen_width = 1280  # 假设屏幕宽度
        position = self.physics.x / screen_width
        if actual_damage >= 80:
            get_audio().play_hit('heavy', position)
        elif actual_damage >= 50:
            get_audio().play_hit('medium', position)
        else:
            get_audio().play_hit('light', position)
        self.health -= actual_damage
        self.health = max(0, self.health)
        
        # 设置硬直
        if hit_type == 'light':
            self.hit_stun_timer = HIT_STUN_LIGHT
        elif hit_type == 'medium':
            self.hit_stun_timer = HIT_STUN_MEDIUM
        else:
            self.hit_stun_timer = HIT_STUN_HEAVY
            
        # 检查是否死亡（血量归零）
        is_dead = self.health <= 0
        
        # 切换到受击状态
        if is_dead:
            # 死亡：播放击倒动画
            self.state_machine.change_state(FighterState.KNOCKDOWN)
            self.physics.vy = -10  # 更强的击飞效果
            self.physics.vx = 5 if attacker and attacker.physics.x < self.physics.x else -5
        elif knockdown or hit_type == 'heavy':
            self.state_machine.change_state(FighterState.KNOCKDOWN)
            self.physics.vy = -8
            self.physics.vx = 3 if attacker and attacker.physics.x < self.physics.x else -3
        elif not self.physics.on_ground:
            self.state_machine.change_state(FighterState.HIT_AIR)
        elif self.input_handler.is_crouching():
            self.state_machine.change_state(FighterState.HIT_CROUCH)
        else:
            self.state_machine.change_state(FighterState.HIT_STAND)
            
        # 重置攻击者的连招
        if attacker:
            attacker.on_hit_connected(self)
            
        return True
        
    def on_hit_connected(self, target, is_jump_attack=False, is_wall_hit=False):
        """攻击命中时的回调
        :param is_jump_attack: 是否跳跃攻击（1.5倍集气）
        :param is_wall_hit: 是否击墙（1.2倍集气 + 增伤）
        """
        # 标记攻击已命中（防止多段攻击多次判定）
        current_state = self.state_machine.current_state
        if current_state and current_state.is_attack:
            current_state.mark_hit_connected()
        
        # 计算集气量
        meter_gain = 15  # 基础集气15点（约0.15格）
        
        if is_jump_attack:
            meter_gain *= 1.5  # 跳跃攻击1.5倍
            
        if is_wall_hit:
            meter_gain *= 1.2  # 击墙1.2倍
        
        # 增加能量
        self.add_meter(int(meter_gain))
            
        # 增加连招数
        if self.combo_count == 0:
            self.combo_count = 1
        self.combo_timer = COMBO_WINDOW
        
    def add_meter(self, amount):
        """增加能量"""
        self.current_meter = min(self.max_meter, self.current_meter + amount)
        
    def get_meter_level(self):
        """获取当前能量等级（0-3）"""
        return self.current_meter // 100
        
    def consume_meter(self, amount):
        """消耗能量"""
        if self.current_meter >= amount:
            self.current_meter -= amount
            return True
        return False
        
    def reset_combo(self):
        """重置连招"""
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_damage_scale = 1.0
        
    def return_to_idle(self):
        """回到待机状态"""
        self.is_blocking = False
        self.is_parrying = False
        self.parry_timer = 0
        self.state_machine.change_state(FighterState.IDLE)
        self.physics.vx = 0  # 停止移动
        
    def _execute_parry(self, attacker):
        """
        执行弹反（Perfect Parry）
        效果：弹开双方，对攻击方造成伤害
        """
        # 1. 对攻击方造成伤害
        attacker.health -= PARRY_DAMAGE
        attacker.health = max(0, attacker.health)
        
        # 2. 弹开双方（基于弹反者朝向）
        knockback_distance = PARRY_KNOCKBACK
        
        # 弹反者向后退（防御后坐力）
        if self.physics.facing_right:
            self.physics.x -= knockback_distance * 0.3
            self.physics.vx = -5
        else:
            self.physics.x += knockback_distance * 0.3
            self.physics.vx = 5
            
        # 攻击方被弹开更远
        if self.physics.facing_right:
            attacker.physics.x += knockback_distance * 0.7
            attacker.physics.vx = 10
        else:
            attacker.physics.x -= knockback_distance * 0.7
            attacker.physics.vx = -10
            
        # 3. 给双方硬直
        self.hit_stun_timer = PARRY_STUN // 2  # 弹反者硬直较短
        attacker.hit_stun_timer = PARRY_STUN   # 攻击者硬直较长
        
        # 4. 结束弹反状态并设置冷却
        self.is_parrying = False
        self.parry_timer = 0
        self.parry_cooldown = PARRY_COOLDOWN  # 使用配置中的冷却时间
        
        # 5. 弹反者短暂无敌
        self.is_invincible = True
        self.invincible_timer = PARRY_INVINCIBLE
        
        # 6. 切换到受击状态（攻击方）
        attacker.state_machine.change_state(FighterState.HIT_STAND)
        
        # 7. 播放弹反特效和音效
        get_audio().play_sfx('skill', volume=1.2)  # 使用技能音效作为弹反音效
        
        # 打印调试信息
        print(f"[PARRY] P{self.player_id} 弹反成功！对 P{attacker.player_id} 造成 {PARRY_DAMAGE} 伤害")
        
        return True
        
    def _update_animation(self):
        """更新动画"""
        if self.use_sprites and self.anim:
            # 获取当前状态
            state = self.state_machine.get_current_state_name()
            
            # 简化跳跃处理：落地后直接回idle
            if self.physics.on_ground and state in [FighterState.JUMP, FighterState.JUMP_FORWARD, FighterState.JUMP_BACK]:
                # 跳跃状态但已经在地面，回到待机
                self.return_to_idle()
            
            # 根据当前状态切换动画
            self._sync_animation_state(state)
            
            # 更新朝向
            self.anim.facing_right = self.physics.facing_right
            
            # 更新动画帧
            self.anim.update()
            
            # 攻击时向前冲刺（限制在动画前半段）
            if state in [FighterState.LIGHT_PUNCH, FighterState.HEAVY_PUNCH, 
                        FighterState.LIGHT_KICK, FighterState.HEAVY_KICK]:
                if self.anim.current_anim and self.anim.anim_frame < self.anim.current_anim.total_frames // 2:
                    # 前半段保持冲刺速度
                    dash_speed = 2
                    self.physics.vx = dash_speed if self.physics.facing_right else -dash_speed
                else:
                    # 后半段停止
                    self.physics.vx = 0
            
    def draw(self, screen):
        """绘制角色"""
        if self.use_sprites and self.anim:
            # 调试：打印空中攻击时的帧信息
            if self.anim.current_anim_name == 'attack1' and not self.physics.on_ground:
                print(f"DEBUG: draw attack1 in air, frame={self.anim.anim_frame}/{self.anim.current_anim.total_frames if self.anim.current_anim else 'N/A'}")
            
            # 使用精灵图绘制
            frame = self.anim.get_current_frame()
            if frame:
                # 计算绘制位置（居中对齐物理体）
                frame_w, frame_h = frame.get_size()
                draw_x = self.physics.x + self.physics.width // 2 - frame_w // 2
                draw_y = self.physics.y + self.physics.height - frame_h
                screen.blit(frame, (draw_x, draw_y))
        else:
            # 备用：绘制色块
            pygame.draw.rect(screen, self.color, 
                            (self.physics.x, self.physics.y, 
                             self.physics.width, self.physics.height))
            
            # 绘制头部
            head_color = (255, 220, 180)
            head_x = self.physics.x + 20
            head_y = self.physics.y
            pygame.draw.ellipse(screen, head_color, (head_x, head_y, 40, 40))
            
            # 绘制朝向指示（只在色块模式下显示）
            eye_offset = 10 if self.physics.facing_right else -10
            pygame.draw.circle(screen, BLACK, 
                              (int(head_x + 20 + eye_offset), int(head_y + 15)), 5)
        
        # 绘制血条
        self._draw_health_bar(screen)
        
        # 调试：绘制碰撞框
        self._draw_hitboxes(screen)
        
    def _draw_health_bar(self, screen):
        """绘制血条"""
        bar_width = 80
        bar_height = 8
        x = self.physics.x
        y = self.physics.y - 20
        
        # 背景
        pygame.draw.rect(screen, DARK_GRAY, (x, y, bar_width, bar_height))
        
        # 血量
        health_percent = self.health / self.max_health
        health_width = int(bar_width * health_percent)
        health_color = GREEN if health_percent > 0.5 else (YELLOW if health_percent > 0.25 else RED)
        pygame.draw.rect(screen, health_color, (x, y, health_width, bar_height))
        
        # 边框
        pygame.draw.rect(screen, WHITE, (x, y, bar_width, bar_height), 1)
        
    def _draw_hitboxes(self, screen):
        """绘制碰撞框（调试用）"""
        from config import HitboxType
        
        for box_type, boxes in self.physics.hitboxes.items():
            color = {
                HitboxType.HITBOX: GREEN,
                HitboxType.HURTBOX: RED,
                HitboxType.PUSHBOX: BLUE
            }.get(box_type, GRAY)
            
            for box in boxes:
                if box.active:
                    pygame.draw.rect(screen, color, 
                                   (box.x, box.y, box.width, box.height), 2)
                   
    def _sync_animation_state(self, state_name):
        """同步游戏状态到动画状态"""
        if not self.use_sprites or not self.anim:
            print(f"DEBUG: no sprites! use={self.use_sprites}, anim={self.anim}")
            return
            
        # 调试：打印跳跃攻击状态
        if state_name in [FighterState.JUMP_PUNCH, FighterState.JUMP_KICK]:
            print(f"DEBUG: sync anim for {state_name}, current={self.anim.current_anim_name}")
            
        # 状态映射表
        # 特殊动画状态（不直接映射）
        special_anims = ['fall_loop', 'land']
        if self.anim.current_anim_name in special_anims:
            # 这些动画由逻辑控制切换，不覆盖
            return
        
        anim_map = {
            FighterState.IDLE: 'idle',
            FighterState.WALK_FORWARD: 'walk',
            FighterState.WALK_BACK: 'walk',
            FighterState.CROUCH: 'parry',
            FighterState.JUMP: 'jump',
            FighterState.JUMP_FORWARD: 'jump',
            FighterState.JUMP_BACK: 'jump',
            FighterState.LIGHT_PUNCH: 'attack1',
            FighterState.HEAVY_PUNCH: 'attack2',
            FighterState.LIGHT_KICK: 'attack1',
            FighterState.HEAVY_KICK: 'attack2',
            FighterState.JUMP_PUNCH: 'attack1',
            FighterState.JUMP_KICK: 'attack1',
            FighterState.HIT_STAND: 'hit',
            FighterState.HIT_CROUCH: 'hit',
            FighterState.HIT_AIR: 'hit',
            FighterState.KNOCKDOWN: 'death',
            FighterState.BLOCK_STAND: 'parry',
            FighterState.BLOCK_CROUCH: 'parry',
            # 新特殊技能动画（复用现有动画）
            FighterState.LIGHTNING_STRIKE: 'attack2',  # 闪电攻击用重击动画
            FighterState.FIRE_BOMB: 'attack2',         # 火焰爆炸用重击动画
            FighterState.DARK_BOLT: 'attack1',         # 暗黑闪电用轻击动画
            FighterState.SPARK_PROJECTILE: 'attack1',  # 火花用轻击动画
        }
        
        anim_name = anim_map.get(state_name, 'idle')
        self.anim.set_animation(anim_name)
        
    def is_dead(self):
        """检查是否死亡"""
        return self.health <= 0
