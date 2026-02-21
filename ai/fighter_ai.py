"""
Fighter AI System - Enhanced Version
Features: Skill usage, parry, combo library, tactics, player behavior analysis
"""

import random
import math
from collections import deque
from config import (
    FighterState, GROUND_Y, 
    SKILL_SPARK_METER, SKILL_DARK_BOLT_METER, 
    SKILL_FIRE_BOMB_METER, SKILL_LIGHTNING_METER,
    HITSTOP_LIGHT
)


class PlayerPatternAnalyzer:
    """Player Pattern Analyzer - For prediction"""
    def __init__(self, max_history=60):
        self.action_history = deque(maxlen=max_history)
        self.attack_pattern = {'high': 0, 'low': 0, 'jump': 0}
        self.defense_gaps = []
        
    def record_action(self, action_type, distance):
        """Record player action"""
        self.action_history.append({
            'action': action_type,
            'distance': distance,
            'timestamp': len(self.action_history)
        })
        
        if action_type in ['jump_attack', 'jump']:
            self.attack_pattern['jump'] += 1
        elif action_type in ['crouch_attack', 'crouch']:
            self.attack_pattern['low'] += 1
        else:
            self.attack_pattern['high'] += 1
            
    def get_attack_tendency(self):
        """Get player attack tendency"""
        total = sum(self.attack_pattern.values())
        if total == 0:
            return 'balanced'
        max_type = max(self.attack_pattern, key=self.attack_pattern.get)
        ratio = self.attack_pattern[max_type] / total
        if ratio > 0.5:
            return max_type
        return 'balanced'
        
    def predict_next_action(self, current_distance):
        """Predict player's next action"""
        if len(self.action_history) < 5:
            return None
        recent = list(self.action_history)[-3:]
        actions = [r['action'] for r in recent]
        if len(set(actions)) == 1:
            return actions[0]
        return None


class ComboLibrary:
    """Combo Library - AI可用的连招集合"""
    
    COMBO_BnB = [
        (FighterState.LIGHT_PUNCH, FighterState.LIGHT_KICK, FighterState.HEAVY_PUNCH),
        (FighterState.CROUCH_LP, FighterState.CROUCH_LK, FighterState.CROUCH_HP),
        (FighterState.LIGHT_PUNCH, FighterState.LIGHT_PUNCH, FighterState.HEAVY_KICK),
    ]
    
    COMBO_PRESSURE = [
        (FighterState.LIGHT_PUNCH, FighterState.LIGHT_PUNCH, FighterState.LIGHT_KICK),
        (FighterState.JUMP_KICK, FighterState.LIGHT_PUNCH, FighterState.HEAVY_PUNCH),
    ]
    
    COMBO_DAMAGE = [
        (FighterState.HEAVY_PUNCH, FighterState.HEAVY_KICK, 'skill'),
        (FighterState.CROUCH_HP, FighterState.HEAVY_KICK, FighterState.HEAVY_PUNCH),
    ]
    
    @classmethod
    def get_random_combo(cls, style='bnb'):
        """Get random combo"""
        combo_map = {
            'bnb': cls.COMBO_BnB,
            'pressure': cls.COMBO_PRESSURE,
            'damage': cls.COMBO_DAMAGE
        }
        combos = combo_map.get(style, cls.COMBO_BnB)
        return random.choice(combos)


class FighterAI:
    """Fighter AI Base Class - Enhanced Version"""
    
    TACTIC_RUSH = 'rush'
    TACTIC_ZONE = 'zone'
    TACTIC_TURTLE = 'turtle'
    TACTIC_PUNISH = 'punish'
    
    def __init__(self, character):
        self.character = character
        self.target = None
        
        self.reaction_time = 5
        self.reaction_timer = 0
        self.aggression = 0.5
        self.defensiveness = 0.5
        self.skill_usage = 0.5
        self.parry_chance = 0.0
        
        self.close_range = 100
        self.mid_range = 280
        self.far_range = 450
        
        # 攻击冷却系统（防止连续攻击导致玩家动不了）
        self.attack_cooldown = 0
        self.min_attack_interval = 35  # 最小攻击间隔增加到35帧（约0.6秒）
        self.last_attack_time = -100
        
        # 动作持续时间（防止抽搐）
        self.action_duration = 0
        self.min_action_duration = {
            'approach': 15,      # 接近至少持续15帧
            'retreat': 10,       # 后退至少10帧
            'defend': 20,        # 防御至少20帧
            'crouch_defend': 20,
            'idle': 10,
            'wait': 15,
        }
        
        self.current_action = None
        self.action_timer = 0
        self.current_combo = None
        self.combo_step = 0
        self.tactic_mode = self.TACTIC_RUSH
        self.tactic_timer = 0
        
        self.analyzer = PlayerPatternAnalyzer()
        self.target_recovery_frames = 0
        self.my_recovery_frames = 0
        
        self.parry_window = 0
        self.last_parry_time = -100
        
        self.skill_cooldowns = {
            'spark': 0,
            'dark_bolt': 0,
            'fire_bomb': 0,
            'lightning': 0
        }
        
    def set_target(self, target):
        """Set target"""
        self.target = target
        
    def update(self):
        """AI main update"""
        if not self.target:
            return
            
        self._update_cooldowns()
        self._analyze_player()
        self._update_tactic()
        
        # Try parry (highest priority)
        parry_success = self._try_parry()
        
        if parry_success:
            self._execute_action()
            return
            
        if self.reaction_timer > 0:
            self.reaction_timer -= 1
            # Keep executing current action during reaction delay
            self._execute_action()
            return
            
        distance = self._get_distance_to_target()
        self._decide_action(distance)
        self._execute_action()
        
    def _update_cooldowns(self):
        """Update cooldowns"""
        for key in self.skill_cooldowns:
            if self.skill_cooldowns[key] > 0:
                self.skill_cooldowns[key] -= 1
        # 更新攻击冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
                
    def _analyze_player(self):
        """Analyze player behavior"""
        if not self.target:
            return
            
        target_state = self.target.state_machine.get_current_state_name()
        distance = self._get_distance_to_target()
        
        if target_state:
            action_type = 'neutral'
            if 'JUMP' in target_state:
                action_type = 'jump_attack' if 'PUNCH' in target_state or 'KICK' in target_state else 'jump'
            elif 'CROUCH' in target_state:
                action_type = 'crouch_attack' if 'PUNCH' in target_state or 'KICK' in target_state else 'crouch'
            elif target_state in ['LIGHT_PUNCH', 'HEAVY_PUNCH', 'LIGHT_KICK', 'HEAVY_KICK']:
                action_type = 'standing_attack'
                
            self.analyzer.record_action(action_type, distance)
            
    def _update_tactic(self):
        """Update tactic based on situation"""
        self.tactic_timer -= 1
        if self.tactic_timer <= 0:
            self._evaluate_tactic()
            self.tactic_timer = random.randint(120, 300)
            
    def _evaluate_tactic(self):
        """Evaluate and switch tactic"""
        health_ratio = self.character.health / self.character.max_health
        target_health_ratio = self.target.health / self.target.max_health
        meter_level = self.character.get_meter_level()
        
        if health_ratio < 0.3:
            self.tactic_mode = self.TACTIC_TURTLE
            return
        if meter_level >= 2 and health_ratio >= target_health_ratio:
            self.tactic_mode = self.TACTIC_RUSH
            return
        tendency = self.analyzer.get_attack_tendency()
        if tendency != 'balanced' and self.defensiveness > 0.6:
            self.tactic_mode = self.TACTIC_PUNISH
            return
        self.tactic_mode = self.TACTIC_ZONE
        
    def _try_parry(self):
        """Try to parry"""
        if not self.target or self.parry_chance <= 0:
            return False
            
        target_state = self.target.state_machine.current_state
        if not target_state or not target_state.is_attack:
            return False
            
        state_frame = self.target.state_machine.get_state_frame()
        active_hitbox = target_state.get_active_hitbox()
        if not active_hitbox:
            return False
            
        distance = self._get_distance_to_target()
        if distance > 120:
            return False
            
        hit_frame = active_hitbox['start']
        frames_until_hit = hit_frame - state_frame
        
        # 放宽弹反窗口：攻击前3-8帧都可以弹反（给玩家更多反应时间）
        if 3 <= frames_until_hit <= 8:
            if random.random() < self.parry_chance:
                self.character.input_handler.set_ai_input('BLOCK')
                print(f"[AI] P{self.character.player_id} attempting parry!")
                return True
        return False
        
    def _decide_action(self, distance):
        """Decide action based on tactic"""
        # If executing uninterruptible action, continue
        if self.current_action and not self._can_interrupt():
            return
        
        # 检查动作最小持续时间（防止抽搐）
        if self.action_duration > 0:
            self.action_duration -= 1
            return  # 继续执行当前动作
        
        # 检查目标是否在硬直中 - 给玩家反击机会
        if self.target and self.target.hit_stun_timer > 0:
            # 目标在硬直，AI也停一下（公平对战）
            if distance < self.close_range:
                self.current_action = 'idle'
                self.action_duration = min(self.target.hit_stun_timer, 15)
                return
        
        # Save old action for debugging
        old_action = self.current_action
        
        # Priority 1: Defense
        if self._should_defend():
            self.current_action = 'defend'
            if old_action != self.current_action:
                print(f"[AI] P{self.character.player_id} decides: defend (dist{distance:.0f})")
                self.action_duration = self.min_action_duration.get('defend', 20)
            return
        
        # Priority 2: Use skill
        if self._should_use_skill(distance):
            if old_action != self.current_action:
                print(f"[AI] P{self.character.player_id} decides: skill {self.current_action} (dist{distance:.0f})")
                self.action_duration = 10  # 技能动作持续10帧
            return
        
        # Priority 3: Act based on tactic
        if self.tactic_mode == self.TACTIC_RUSH:
            self._rush_behavior(distance)
        elif self.tactic_mode == self.TACTIC_ZONE:
            self._zone_behavior(distance)
        elif self.tactic_mode == self.TACTIC_TURTLE:
            self._turtle_behavior(distance)
        elif self.tactic_mode == self.TACTIC_PUNISH:
            self._punish_behavior(distance)
        
        # Debug output
        if old_action != self.current_action and self.current_action:
            print(f"[AI] P{self.character.player_id} decides: {self.current_action} (dist{distance:.0f}, tactic{self.tactic_mode})")
        
        # 设置新动作的持续时间（防止抽搐）
        if old_action != self.current_action:
            self.action_duration = self.min_action_duration.get(self.current_action, 5)
            
    def _should_use_skill(self, distance):
        """Decide whether to use skill - 近距离不使用远程技能"""
        # 近距离（<120）不使用任何远程技能
        if distance < 120:
            return False
            
        meter = self.character.current_meter
        meter_level = self.character.get_meter_level()
        
        # 0能量 - 火花（只在中远距离使用）
        if meter_level == 0:
            if distance > 180 and self.skill_cooldowns['spark'] <= 0:
                if random.random() < self.skill_usage * 0.5:
                    self.current_action = 'skill_spark'
                    self.skill_cooldowns['spark'] = 60
                    return True
            return False
            
        r = random.random()
        
        # 3格 - 闪电（需要近距离但不要太近）
        if meter >= SKILL_LIGHTNING_METER and self.skill_cooldowns['lightning'] <= 0:
            if 120 < distance < 400 and r < self.skill_usage * 0.4:
                self.current_action = 'skill_lightning'
                self.skill_cooldowns['lightning'] = 180
                return True
                
        # 2格 - 火焰爆炸（中距离）
        if meter >= SKILL_FIRE_BOMB_METER and self.skill_cooldowns['fire_bomb'] <= 0:
            if 150 < distance < 350 and r < self.skill_usage * 0.5:
                self.current_action = 'skill_fire_bomb'
                self.skill_cooldowns['fire_bomb'] = 120
                return True
                
        # 1格 - 暗黑闪电（快速，可以稍近）
        if meter >= SKILL_DARK_BOLT_METER and self.skill_cooldowns['dark_bolt'] <= 0:
            if 120 < distance < 250 and r < self.skill_usage * 0.6:
                self.current_action = 'skill_dark_bolt'
                self.skill_cooldowns['dark_bolt'] = 90
                return True
                
        # 0能量 - 火花（远距离骚扰）
        if self.skill_cooldowns['spark'] <= 0 and distance > 200:
            if r < self.skill_usage * 0.3:
                self.current_action = 'skill_spark'
                self.skill_cooldowns['spark'] = 60
                return True
                
        return False
        
    def _rush_behavior(self, distance):
        """Rush down tactic"""
        r = random.random()
        # 非常近的时候不要继续接近，避免推挤卡住
        if distance < 60:
            # 近距离直接攻击，不继续移动
            if r < 0.5 * self.aggression:
                self.current_action = 'light_attack'
            elif r < 0.8:
                self.current_action = 'crouch_attack'
            else:
                self.current_action = 'combo_pressure'
        elif distance < self.close_range:
            if r < 0.4 * self.aggression:
                self.current_action = 'combo_pressure'
            elif r < 0.7 * self.aggression:
                self.current_action = 'light_attack'
            elif r < 0.85:
                self.current_action = 'throw'
            else:
                self.current_action = 'crouch_attack'
        elif distance < self.mid_range:
            if r < 0.6:
                self.current_action = 'approach'
            elif r < 0.8:
                self.current_action = 'jump_attack'
            else:
                self.current_action = 'dash_in'
        else:
            if r < 0.5:
                self.current_action = 'approach'
            else:
                self.current_action = 'jump_in'
                
    def _zone_behavior(self, distance):
        """Zone control tactic - 控制中距离，但近距离会反击"""
        r = random.random()
        if distance < 80:  # 很近时反击而不是逃跑
            if r < 0.6 * self.aggression:
                self.current_action = 'light_attack'
            elif r < 0.8:
                self.current_action = 'crouch_attack'
            else:
                self.current_action = 'defend'  # 偶尔防御
        elif distance < self.close_range:
            # 中等距离可以选择后撤重新拉开
            if r < 0.3:
                self.current_action = 'push_away'
            elif r < 0.5:
                self.current_action = 'retreat'
            else:
                self.current_action = 'poke'  # 主要用牵制攻击
        elif distance < self.mid_range:
            if r < 0.4 * self.aggression:
                self.current_action = 'poke'
            elif r < 0.6:
                self.current_action = 'crouch_defend'
            else:
                self.current_action = 'idle'
        else:
            if r < 0.6:
                self.current_action = 'approach'
            else:
                self.current_action = 'wait'
                
    def _turtle_behavior(self, distance):
        """Turtle tactic - defensive play"""
        r = random.random()
        if distance < self.close_range:
            if r < 0.6:
                self.current_action = 'defend'
            elif r < 0.8:
                self.current_action = 'crouch_defend'
            else:
                self.current_action = 'push_away'
        elif distance < self.mid_range:
            if r < 0.5:
                self.current_action = 'crouch_defend'
            else:
                self.current_action = 'defend'
        else:
            if r < 0.3:
                self.current_action = 'crouch'
            else:
                self.current_action = 'wait'
                
    def _punish_behavior(self, distance):
        """Punish tactic - counter attack"""
        target_state = self.target.state_machine.current_state
        target_frame = self.target.state_machine.get_state_frame()
        if target_state and target_state.is_attack:
            if target_frame > target_state.duration * 0.7:
                if distance < self.close_range:
                    self.current_action = 'punish_combo'
                else:
                    self.current_action = 'approach'
                return
        if distance < self.close_range:
            self.current_action = 'defend'
        else:
            self.current_action = 'crouch_defend'
            
    def _should_defend(self):
        """Check if should defend"""
        if not self.target:
            return False
        target_state = self.target.state_machine.current_state
        if not target_state or not target_state.is_attack:
            return False
        distance = self._get_distance_to_target()
        active_hitbox = target_state.get_active_hitbox()
        attack_range = 120
        if active_hitbox:
            attack_range = active_hitbox['hitbox'].get('x', 120) + 50
        if distance > attack_range:
            return False
        base_defend_chance = self.defensiveness
        target_state_name = self.target.state_machine.get_current_state_name()
        if 'HEAVY' in target_state_name or 'ULTIMATE' in target_state_name:
            base_defend_chance *= 1.5
        elif 'JUMP' in target_state_name:
            base_defend_chance *= 0.8
        tendency = self.analyzer.get_attack_tendency()
        if tendency == 'high' and 'CROUCH' not in target_state_name:
            base_defend_chance *= 1.2
        elif tendency == 'low' and 'CROUCH' in target_state_name:
            base_defend_chance *= 1.2
        return random.random() < min(0.95, base_defend_chance)
        
    def _can_interrupt(self):
        """Check if can interrupt current action"""
        current_state = self.character.state_machine.get_current_state_name()
        interruptable = [FighterState.IDLE, FighterState.WALK_FORWARD, 
                        FighterState.WALK_BACK, FighterState.CROUCH,
                        FighterState.BLOCK_STAND, FighterState.BLOCK_CROUCH]
        if current_state in interruptable:
            return True
        state_obj = self.character.state_machine.current_state
        if state_obj and state_obj.is_finished():
            return True
        return False
        
    def _get_distance_to_target(self):
        """Get distance to target"""
        dx = self.target.physics.x - self.character.physics.x
        dy = self.target.physics.y - self.character.physics.y
        return math.sqrt(dx * dx + dy * dy)
        
    def _is_attack_action(self, action):
        """检查是否是攻击类动作"""
        attack_actions = [
            'light_attack', 'heavy_attack', 'crouch_attack',
            'combo', 'combo_pressure', 'punish_combo',
            'throw', 'poke', 'push_away', 'dash_in'
        ]
        return action in attack_actions or action.startswith('skill_')
        
    def _execute_action(self):
        """Execute decided action"""
        # 检查攻击冷却 - 如果冷却中且是攻击动作，改为待机
        if self._is_attack_action(self.current_action) and self.attack_cooldown > 0:
            # 冷却中，改为防御或待机
            if self._get_distance_to_target() < self.close_range:
                self._do_defend()
            else:
                self._do_idle()
            return
            
        action_map = {
            'defend': self._do_defend,
            'crouch_defend': self._do_crouch_defend,
            'light_attack': self._do_light_attack,
            'heavy_attack': self._do_heavy_attack,
            'crouch_attack': self._do_crouch_attack,
            'combo': self._do_combo,
            'combo_pressure': self._do_combo_pressure,
            'punish_combo': self._do_punish_combo,
            'retreat': self._do_retreat,
            'approach': self._do_approach,
            'jump_attack': self._do_jump_attack,
            'jump_in': self._do_jump_in,
            'crouch': self._do_crouch,
            'throw': self._do_throw,
            'poke': self._do_poke,
            'push_away': self._do_push_away,
            'dash_in': self._do_dash_in,
            'wait': self._do_idle,
            'idle': self._do_idle,
            'skill_spark': self._do_skill_spark,
            'skill_dark_bolt': self._do_skill_dark_bolt,
            'skill_fire_bomb': self._do_skill_fire_bomb,
            'skill_lightning': self._do_skill_lightning,
        }
        handler = action_map.get(self.current_action)
        if handler:
            handler()
            # 如果是攻击动作，设置冷却
            if self._is_attack_action(self.current_action):
                self.attack_cooldown = self.min_attack_interval
            
    def _do_defend(self):
        self.character.input_handler.set_ai_input('BLOCK')
        
    def _do_crouch_defend(self):
        self.character.input_handler.set_ai_input('DOWN')
        self.character.input_handler.set_ai_input('BLOCK')
        
    def _do_light_attack(self):
        r = random.random()
        if r < 0.5:
            self.character.input_handler.set_ai_input('LIGHT_PUNCH')
        else:
            self.character.input_handler.set_ai_input('LIGHT_KICK')
            
    def _do_heavy_attack(self):
        r = random.random()
        if r < 0.5:
            self.character.input_handler.set_ai_input('HEAVY_PUNCH')
        else:
            self.character.input_handler.set_ai_input('HEAVY_KICK')
            
    def _do_crouch_attack(self):
        self.character.input_handler.set_ai_input('DOWN')
        r = random.random()
        if r < 0.5:
            self.character.input_handler.set_ai_input('LIGHT_PUNCH')
        else:
            self.character.input_handler.set_ai_input('LIGHT_KICK')
            
    def _do_combo(self):
        combo = ComboLibrary.get_random_combo('bnb')
        self._execute_combo_steps(combo)
        
    def _do_combo_pressure(self):
        combo = ComboLibrary.get_random_combo('pressure')
        self._execute_combo_steps(combo)
        
    def _do_punish_combo(self):
        combo = ComboLibrary.get_random_combo('damage')
        self._execute_combo_steps(combo)
        
    def _execute_combo_steps(self, combo):
        if not self.current_combo or self.current_combo != combo:
            self.current_combo = combo
            self.combo_step = 0
        current_state = self.character.state_machine.get_current_state_name()
        if self.combo_step < len(combo):
            next_move = combo[self.combo_step]
            if next_move == 'skill':
                if self.character.get_meter_level() > 0:
                    self._do_skill_fire_bomb()
                else:
                    self._do_heavy_attack()
                self.current_combo = None
            elif current_state == FighterState.IDLE or self._can_interrupt():
                if 'CROUCH' in next_move:
                    self.character.input_handler.set_ai_input('DOWN')
                attack_key = next_move.replace('CROUCH_', '')
                self.character.input_handler.set_ai_input(attack_key)
                self.combo_step += 1
                if self.combo_step >= len(combo):
                    self.current_combo = None
                    
    def _do_retreat(self):
        self.character.input_handler.set_ai_input('LEFT' if self.character.physics.facing_right else 'RIGHT')
        
    def _do_approach(self):
        """接近目标，但如果非常近则直接攻击"""
        distance = self._get_distance_to_target()
        
        # 如果非常近（<70），直接攻击而不是继续接近（避免推挤卡顿）
        if distance < 70:
            self._do_light_attack()
            return
            
        self.character.input_handler.set_ai_input('RIGHT' if self.character.physics.facing_right else 'LEFT')
        
    def _do_jump_attack(self):
        self.character.input_handler.set_ai_input('UP')
        if not self.character.physics.on_ground:
            self._do_light_attack()
            
    def _do_jump_in(self):
        self.character.input_handler.set_ai_input('UP')
        direction = 'RIGHT' if self.character.physics.facing_right else 'LEFT'
        self.character.input_handler.set_ai_input(direction)
        
    def _do_crouch(self):
        self.character.input_handler.set_ai_input('DOWN')
        if random.random() < 0.3 * self.aggression:
            self._do_crouch_attack()
            
    def _do_throw(self):
        self._do_heavy_attack()
        
    def _do_poke(self):
        self.character.input_handler.set_ai_input('LIGHT_PUNCH')
        
    def _do_push_away(self):
        self._do_retreat()
        self._do_light_attack()
        
    def _do_dash_in(self):
        self._do_approach()
        if random.random() < 0.5:
            self._do_light_attack()
            
    def _do_idle(self):
        pass
        
    def _do_skill_spark(self):
        self.character.input_handler.set_ai_input('SKILL_SPARK')
        
    def _do_skill_dark_bolt(self):
        self.character.input_handler.set_ai_input('SKILL_DARK_BOLT')
        
    def _do_skill_fire_bomb(self):
        self.character.input_handler.set_ai_input('SKILL_FIRE_BOMB')
        
    def _do_skill_lightning(self):
        self.character.input_handler.set_ai_input('SKILL_LIGHTNING')


class EasyAI(FighterAI):
    """Easy Difficulty AI"""
    def __init__(self, character):
        super().__init__(character)
        self.reaction_time = 12
        self.aggression = 0.25
        self.defensiveness = 0.3
        self.skill_usage = 0.1
        self.parry_chance = 0.0
        
    def _should_use_skill(self, distance):
        if random.random() < 0.02:
            self.current_action = 'skill_spark'
            return True
        return False
        
    def _try_parry(self):
        return False


class NormalAI(FighterAI):
    """Normal Difficulty AI"""
    def __init__(self, character):
        super().__init__(character)
        self.reaction_time = 6
        self.aggression = 0.5
        self.defensiveness = 0.5
        self.skill_usage = 0.4
        self.parry_chance = 0.05
        
    def _should_defend(self):
        if not self.target:
            return False
        target_state = self.target.state_machine.current_state
        if not target_state or not target_state.is_attack:
            return False
        distance = self._get_distance_to_target()
        if distance > 130:
            return False
        return random.random() < self.defensiveness * 0.85


class HardAI(FighterAI):
    """Hard Difficulty AI"""
    def __init__(self, character):
        super().__init__(character)
        self.reaction_time = 2
        self.aggression = 0.85
        self.defensiveness = 0.85
        self.skill_usage = 0.8
        self.parry_chance = 0.35
        self.tactic_timer = 90
        
    def update(self):
        super().update()
        if self._predict_jump_attack():
            if not self.character.physics.on_ground:
                self.character.input_handler.set_ai_input('LIGHT_PUNCH')
                
    def _predict_jump_attack(self):
        if not self.target:
            return False
        if not self.target.physics.on_ground:
            dx = self.target.physics.x - self.character.physics.x
            dy = self.target.physics.y - self.character.physics.y
            if dy < -30 and abs(dx) < 100:
                return True
        return False
        
    def _try_parry(self):
        if not self.target:
            return False
        target_state = self.target.state_machine.current_state
        if not target_state or not target_state.is_attack:
            return False
        active_hitbox = target_state.get_active_hitbox()
        if not active_hitbox:
            return False
        distance = self._get_distance_to_target()
        if distance > 100:
            return False
        state_frame = self.target.state_machine.get_state_frame()
        hit_start = active_hitbox['start']
        # 放宽弹反窗口：攻击前3-8帧（与基类一致，给玩家更多反应时间）
        if hit_start - 8 <= state_frame <= hit_start - 3:
            if random.random() < self.parry_chance:
                self.character.input_handler.set_ai_input('BLOCK')
                print(f"[AI-HARD] P{self.character.player_id} perfect parry!")
                return True
        return False
        
    def _should_defend(self):
        if not self.target:
            return False
        target_state = self.target.state_machine.current_state
        if not target_state:
            return False
        distance = self._get_distance_to_target()
        if target_state.is_attack:
            attack_range = 150
            active_hitbox = target_state.get_active_hitbox()
            if active_hitbox:
                attack_range = active_hitbox['hitbox'].get('x', 150) + 40
            if distance <= attack_range:
                return random.random() < 0.90
        target_state_name = self.target.state_machine.get_current_state_name()
        if 'SKILL' in target_state_name or 'SPARK' in target_state_name:
            if distance < 400:
                if random.random() < 0.5:
                    self.character.input_handler.set_ai_input('DOWN')
                return random.random() < 0.7
        return False
        
    def _should_use_skill(self, distance):
        meter = self.character.current_meter
        meter_level = self.character.get_meter_level()
        if meter >= SKILL_LIGHTNING_METER:
            target_state = self.target.state_machine.current_state
            if target_state and (target_state.is_hit or target_state.is_finished()):
                if self.skill_cooldowns['lightning'] <= 0:
                    self.current_action = 'skill_lightning'
                    self.skill_cooldowns['lightning'] = 120
                    return True
        return super()._should_use_skill(distance)
        
    def _decide_action(self, distance):
        target_state = self.target.state_machine.current_state
        if target_state and target_state.is_hit:
            distance = self._get_distance_to_target()
            if distance < self.close_range:
                self.current_action = 'punish_combo'
                return
        super()._decide_action(distance)
