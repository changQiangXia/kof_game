"""
游戏主循环和逻辑
"""

import pygame
import sys
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE, GROUND_Y,
    FighterState, WHITE, BLACK, GRAY, YELLOW,
    SKILL_SPARK_DAMAGE, SKILL_SPARK_SPEED, SKILL_SPARK_STUN, SKILL_SPARK_RANGE,
    SKILL_DARK_BOLT_DAMAGE, SKILL_FIRE_BOMB_DAMAGE, SKILL_LIGHTNING_DAMAGE,
    HITSTOP_LIGHT, HITSTOP_MEDIUM, HITSTOP_HEAVY, HITSTOP_PARRY, HITSTOP_SKILL
)
from engine.physics import PhysicsWorld
from characters.base_character import BaseCharacter
from ai.fighter_ai import EasyAI, NormalAI, HardAI
from ui.hud import HUD
from ui.menu import MainMenu, PauseMenu, GameOverMenu, CharacterSelectMenu
from effects.visual_effects import EffectManager
from engine.audio_manager import get_audio
from engine.font_manager import FontManager


class Game:
    """游戏主类"""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 游戏状态
        self.game_state = "MENU"  # MENU, SELECT, GAME, PAUSE, GAMEOVER
        
        # 游戏模式
        self.game_mode = "1Pvs2P"  # 1Pvs2P, 1PvsCPU
        self.ai_difficulty = "NORMAL"
        
        # 游戏对象
        self.physics_world = PhysicsWorld(GROUND_Y)
        self.player1 = None
        self.player2 = None
        self.ai = None
        
        # UI
        self.hud = HUD()
        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.game_over_menu = GameOverMenu()
        self.char_select_menu = CharacterSelectMenu()
        
        # 特效
        self.effects = EffectManager()
        
        # 屏幕震动
        self.screen_shake = 0
        
        # 死亡动画等待
        self.death_animation_timer = 0
        self.pending_winner = None
        
        # 加载背景
        self.background = self._load_background()
        
        # 游戏数据
        self.round = 1
        self.max_rounds = 3
        
        # 火花远程技能列表（可弹反的飞行道具）
        self.spark_projectiles = []
        
        # 击中冻结 (Hitstop)
        self.hitstop_frames = 0  # 当前冻结剩余帧数
        self.hitstop_victims = []  # 被冻结的对象 (player1, player2, effects)
        
    def _load_background(self):
        """加载游戏背景"""
        try:
            bg_path = "assets/background/Snowy-mountains-parallax-background-v1/background.png"
            bg = pygame.image.load(bg_path).convert()
            # 缩放到屏幕大小
            bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
            return bg
        except Exception as e:
            print(f"Failed to load background: {e}")
            return None
        
    def run(self):
        """主循环"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 获取帧时间
            
            # 事件处理
            self._handle_events()
            
            # 更新
            self._update()
            
            # 绘制
            self._draw()
            
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()
        
    def _handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == "GAME":
                        self.game_state = "PAUSE"
                        get_audio().pause_bgm()
                        get_audio().play_ui('pause')
                    elif self.game_state == "PAUSE":
                        self.game_state = "GAME"
                        get_audio().resume_bgm()
                        get_audio().play_ui('confirm')
                        
    def _update(self):
        """更新游戏"""
        if self.game_state == "MENU":
            self._update_menu()
        elif self.game_state == "SELECT":
            self._update_character_select()
        elif self.game_state == "GAME":
            self._update_game()
        elif self.game_state == "PAUSE":
            self._update_pause()
        elif self.game_state == "GAMEOVER":
            self._update_gameover()
            
    def _update_menu(self):
        """更新主菜单"""
        # 播放菜单BGM（如果没有播放）
        get_audio().play_bgm('celtic_main_menu_music.mp3')
        
        result = self.main_menu.update()
        
        if result == 0:  # 1P vs 2P
            self.game_mode = "1Pvs2P"
            self.game_state = "GAME"
            get_audio().stop_bgm()
            self._start_game()
        elif result == 1:  # 1P vs CPU
            self.game_mode = "1PvsCPU"
            self.game_state = "GAME"
            get_audio().stop_bgm()
            self._start_game()
        elif result == 2:  # Tutorial
            pass  # 暂不实现
        elif result == 3:  # Exit
            self.running = False
            
    def _update_character_select(self):
        """更新角色选择"""
        result = self.char_select_menu.update()
        if result == "confirm":
            self.game_state = "GAME"
            self._start_game()
            
    def _update_game(self):
        """更新游戏逻辑"""
        # 处理击中冻结 (Hitstop) - 如果正在冻结，大部分逻辑暂停
        if self._update_hitstop():
            # 冻结期间仍然更新特效（让命中特效继续播放）
            self.effects.update()
            # 更新HUD（显示伤害数字等）
            self.hud.update(
                self.player1.health if self.player1 else 0,
                self.player2.health if self.player2 else 0,
                self.player1.combo_count if self.player1 else 0,
                self.player2.combo_count if self.player2 else 0,
                self.player1.current_meter if self.player1 else 0,
                self.player2.current_meter if self.player2 else 0
            )
            return  # 冻结期间跳过其他更新
        
        # 如果正在等待死亡动画
        if self.death_animation_timer > 0:
            # 死亡的角色继续播放死亡动画，活着的角色回到待机
            if self.player1 and self.player1.is_dead():
                self.player1._update_animation()  # 播放死亡动画
            elif self.player1:
                self.player1.return_to_idle()  # 活着的回到待机
                
            if self.player2 and self.player2.is_dead():
                self.player2._update_animation()  # 播放死亡动画
            elif self.player2:
                self.player2.return_to_idle()  # 活着的回到待机
            
            # 更新特效
            self.effects.update()
            if self.screen_shake > 0:
                self.screen_shake -= 1
            self.hud.update(
                self.player1.health if self.player1 else 0,
                self.player2.health if self.player2 else 0,
                0, 0,
                self.player1.current_meter if self.player1 else 0,
                self.player2.current_meter if self.player2 else 0
            )
            # 检查游戏结束（等待计时器）
            self._check_game_end()
            return
        
        # 正常更新玩家
        if self.player1:
            self.player1.update(self.player2)
        if self.player2:
            self.player2.update(self.player1)
            
        # 更新AI
        if self.ai:
            self.ai.update()
            
        # 更新物理
        self.physics_world.update(0.8)
        
        # 处理新特殊技能
        self._handle_special_skills()
        
        # 处理碰撞
        if self.player1 and self.player2:
            self._handle_collision()
            
        # 更新HUD
        self.hud.update(
            self.player1.health if self.player1 else 0,
            self.player2.health if self.player2 else 0,
            self.player1.combo_count if self.player1 else 0,
            self.player2.combo_count if self.player2 else 0,
            self.player1.current_meter if self.player1 else 0,
            self.player2.current_meter if self.player2 else 0
        )
        
        # 播放倒计时音效
        self._play_countdown_sound()
        
        # 更新特效
        self.effects.update()
        
        # 减少屏幕震动
        if self.screen_shake > 0:
            self.screen_shake -= 1
        
        # 检查游戏结束条件
        self._check_game_end()
        
    def _handle_collision(self):
        """处理角色间碰撞"""
        # 推挤处理
        self.physics_world.resolve_push(
            self.player1.physics, 
            self.player2.physics
        )
        
        # 攻击碰撞检测
        collision = self.physics_world.check_collision(
            self.player1.physics,
            self.player2.physics
        )
        
        if collision:
            attacker = collision['attacker']
            defender = collision['defender']
            hit_point = collision['hit_point']
            
            # 获取攻击者角色对象
            attacker_char = self.player1 if attacker == self.player1.physics else self.player2
            defender_char = self.player2 if defender == self.player2.physics else self.player1
            
            # 获取当前攻击状态
            attack_state = attacker_char.state_machine.current_state
            if attack_state and attack_state.is_attack:
                active_hitbox = attack_state.get_active_hitbox()
                if active_hitbox and not active_hitbox['has_hit']:
                    damage = active_hitbox['damage']
                    
                    # 判定攻击类型
                    hit_type = 'light'
                    if damage > 80:
                        hit_type = 'heavy'
                    elif damage > 50:
                        hit_type = 'medium'
                    
                    # 判断是否跳跃攻击
                    is_jump_attack = attacker_char.state_machine.get_current_state_name() in [
                        FighterState.JUMP_PUNCH, FighterState.JUMP_KICK
                    ]
                    
                    # 判断是否击墙（defender在屏幕边缘）
                    is_wall_hit = defender_char.physics.x <= 10 or defender_char.physics.x >= 1200
                    
                    # 击墙增伤
                    if is_wall_hit:
                        damage = int(damage * 1.2)
                    
                    # 记录攻击者（用于集气）
                    original_attacker = attacker_char
                    
                    # 检查是否是弹反（在 take_hit 之前检查，因为弹反会改变状态）
                    is_parry = defender_char.is_parrying and defender_char.is_blocking
                    if is_parry:
                        # 弹反会在 take_hit 内部处理，这里只是记录用于特效
                        print(f"[GAME] Detected parry from P{defender_char.player_id}")
                        
                    # 应用伤害
                    hit_success = defender_char.take_hit(
                        damage, 
                        hit_type, 
                        knockdown=(hit_type == 'heavy'),
                        attacker=attacker_char
                    )
                    
                    # 检测弹反是否成功执行（通过检查 defender 是否不再处于弹反状态且攻击未命中）
                    parry_executed = is_parry and not hit_success and not defender_char.is_parrying
                    
                    if parry_executed:
                        # 弹反成功，创建特殊特效
                        self.effects.create_parry_effect(
                            int((attacker_char.physics.x + defender_char.physics.x) / 2),
                            int((attacker_char.physics.y + defender_char.physics.y) / 2)
                        )
                        # 屏幕强震动
                        self.screen_shake = 20
                        
                        # 弹反触发更强的击中冻结
                        self._trigger_hitstop('parry', attacker_char, defender_char)
                        
                    elif hit_success:
                        # 攻击命中回调（集气）
                        original_attacker.on_hit_connected(
                            defender_char, 
                            is_jump_attack=is_jump_attack,
                            is_wall_hit=is_wall_hit
                        )
                        
                        # 创建特效
                        self.effects.create_hit_effect(
                            int(hit_point[0]), 
                            int(hit_point[1]),
                            hit_type
                        )
                        
                        # 触发击中冻结 (Hitstop) - 增强打击感
                        self._trigger_hitstop(hit_type, attacker_char, defender_char)
                        
                        # 屏幕震动（根据攻击力度）
                        if hit_type == 'heavy':
                            self.screen_shake = 15
                        elif hit_type == 'medium':
                            self.screen_shake = 8
                        else:
                            self.screen_shake = 5
                        
    def _trigger_hitstop(self, hit_type, attacker=None, defender=None):
        """
        触发击中冻结 (Hitstop)
        格斗游戏的核心打击感机制 - 命中瞬间暂停几帧
        """
        # 根据攻击类型决定冻结帧数
        hitstop_map = {
            'light': HITSTOP_LIGHT,
            'medium': HITSTOP_MEDIUM,
            'heavy': HITSTOP_HEAVY,
            'parry': HITSTOP_PARRY
        }
        
        frames = hitstop_map.get(hit_type, HITSTOP_LIGHT)
        
        # 设置冻结帧数
        self.hitstop_frames = frames
        
        # 记录需要冻结的对象
        self.hitstop_victims = []
        if attacker:
            self.hitstop_victims.append(attacker)
        if defender:
            self.hitstop_victims.append(defender)
        
        # 打印调试信息
        print(f"[HITSTOP] {hit_type} attack - freezing for {frames} frames")
        
    def _update_hitstop(self):
        """更新击中冻结状态"""
        if self.hitstop_frames > 0:
            self.hitstop_frames -= 1
            
            # 冻结期间，暂停受害者的动画更新
            for victim in self.hitstop_victims:
                # 暂停状态机（保持当前帧）
                if hasattr(victim, 'state_machine'):
                    victim.state_machine.hitstop_pause = True
            
            # 冻结结束，恢复所有对象
            if self.hitstop_frames <= 0:
                for victim in self.hitstop_victims:
                    if hasattr(victim, 'state_machine'):
                        victim.state_machine.hitstop_pause = False
                self.hitstop_victims = []
                print("[HITSTOP] Resumed")
                
        return self.hitstop_frames > 0
        
    def _handle_special_skills(self):
        """处理新特殊技能（闪电/火焰/暗黑/火花）"""
        if not self.player1 or not self.player2:
            return
            
        players = [self.player1, self.player2]
        
        for player in players:
            opponent = self.player2 if player == self.player1 else self.player1
            current_state = player.state_machine.get_current_state_name()
            state_frame = player.state_machine.get_state_frame()
            
            # 闪电攻击（3格）- 预警系统
            if current_state == FighterState.LIGHTNING_STRIKE:
                # 第5帧：显示预警标记（给玩家反应时间）
                if state_frame == 5:
                    # 在对手头顶显示预警
                    self.effects.create_warning_marker(
                        int(opponent.physics.x + opponent.physics.width / 2),
                        int(opponent.physics.y - 50)
                    )
                
                # 第12帧：触发伤害（延迟2帧，给躲避时间）
                if state_frame == 12:
                    # 在对手位置召唤闪电
                    self.effects.create_lightning_strike(
                        int(opponent.physics.x + opponent.physics.width / 2),
                        int(opponent.physics.y + opponent.physics.height / 2)
                    )
                    # 检查对手是否跳起（空中）- 放宽判定：只要离地就算空中
                    if opponent.physics.on_ground:
                        # 对手在地面，造成伤害
                        opponent.health -= SKILL_LIGHTNING_DAMAGE
                        opponent.health = max(0, opponent.health)
                        opponent.hit_stun_timer = 60  # 1秒硬直
                        opponent.state_machine.change_state(FighterState.HIT_STAND)
                        self.screen_shake = 20
                        # 播放音效
                        get_audio().play_hit('heavy', opponent.physics.x / 1280)
                        # 技能命中触发冻结
                        self._trigger_hitstop('skill', player, opponent)
                    else:
                        # 对手在空中，闪避成功！
                        print(f"[DODGE] P{opponent.player_id} 跳起躲避了闪电攻击！")
                        # 播放闪避音效
                        get_audio().play_sfx('ui', volume=0.8)
                
            # 火焰爆炸（2格）- 第8帧触发
            elif current_state == FighterState.FIRE_BOMB and state_frame == 8:
                # 在对手位置爆炸
                self.effects.create_fire_bomb(
                    int(opponent.physics.x + opponent.physics.width / 2),
                    int(opponent.physics.y + opponent.physics.height / 2)
                )
                # 造成伤害
                opponent.health -= SKILL_FIRE_BOMB_DAMAGE
                opponent.health = max(0, opponent.health)
                opponent.hit_stun_timer = 45
                opponent.state_machine.change_state(FighterState.HIT_STAND)
                self.screen_shake = 15
                get_audio().play_hit('heavy', opponent.physics.x / 1280)
                # 技能命中触发冻结
                self._trigger_hitstop('skill', player, opponent)
                
            # 暗黑闪电（1格）- 第5帧发射飞行道具
            elif current_state == FighterState.DARK_BOLT and state_frame == 5:
                # 创建暗黑闪电特效（飞行道具）
                self.effects.create_dark_bolt(
                    int(player.physics.x + (80 if player.physics.facing_right else -80)),
                    int(player.physics.y + player.physics.height / 2),
                    player.physics.facing_right
                )
                # 立即造成伤害（瞬发）
                if abs(player.physics.x - opponent.physics.x) < 200:  # 射程限制
                    opponent.health -= SKILL_DARK_BOLT_DAMAGE
                    opponent.health = max(0, opponent.health)
                    opponent.hit_stun_timer = 30
                    opponent.state_machine.change_state(FighterState.HIT_STAND)
                    get_audio().play_hit('medium', opponent.physics.x / 1280)
                    # 技能命中触发冻结
                    self._trigger_hitstop('skill', player, opponent)
                    
            # 火花（0格，远程飞行道具）- 第3帧发射
            elif current_state == FighterState.SPARK_PROJECTILE and state_frame == 3:
                # 创建火花飞行道具
                spark = self.effects.create_spark_projectile(
                    int(player.physics.x + (60 if player.physics.facing_right else -60)),
                    int(player.physics.y + player.physics.height / 2 - 20),
                    player.physics.facing_right,
                    player.player_id
                )
                self.spark_projectiles.append({
                    'effect': spark,
                    'owner': player.player_id,
                    'damage': SKILL_SPARK_DAMAGE,
                    'active': True
                })
                
        # 更新火花飞行道具
        self._update_spark_projectiles()
        
    def _update_spark_projectiles(self):
        """更新火花飞行道具，处理命中和弹反"""
        for spark_data in self.spark_projectiles[:]:
            spark = spark_data['effect']
            
            # 检查是否还在活动
            if not spark.active or spark.is_finished():
                if spark in self.effects.effects:
                    self.effects.effects.remove(spark)
                self.spark_projectiles.remove(spark_data)
                continue
                
            # 获取目标玩家
            target = self.player1 if spark_data['owner'] == 2 else self.player2
            
            # 检查碰撞（简单距离检测）
            dx = spark.x - (target.physics.x + target.physics.width / 2)
            dy = spark.y - (target.physics.y + target.physics.height / 2)
            distance = (dx ** 2 + dy ** 2) ** 0.5
            
            if distance < 60:  # 命中距离
                # 检查目标是否在弹反状态
                if target.is_parrying and target.is_blocking:
                    # 弹反成功！抵消火花
                    print(f"[PARRY] P{target.player_id} 弹反了火花！")
                    get_audio().play_sfx('block')
                    self.effects.create_block_effect(int(spark.x), int(spark.y))
                    spark.active = False
                    # 火花弹反触发冻结
                    attacker = self.player1 if spark_data['owner'] == 1 else self.player2
                    self._trigger_hitstop('parry', attacker, target)
                else:
                    # 命中！造成低伤害和1秒硬直
                    print(f"[SPARK] 火花命中 P{target.player_id}！")
                    target.health -= spark_data['damage']
                    target.health = max(0, target.health)
                    target.hit_stun_timer = SKILL_SPARK_STUN  # 1秒硬直
                    target.state_machine.change_state(FighterState.HIT_STAND)
                    get_audio().play_hit('light', target.physics.x / 1280)
                    self.effects.create_hit_effect(int(spark.x), int(spark.y), 'light')
                    # 火花命中触发轻攻击冻结
                    attacker = self.player1 if spark_data['owner'] == 1 else self.player2
                    self._trigger_hitstop('light', attacker, target)
                    
                # 移除火花
                if spark in self.effects.effects:
                    self.effects.effects.remove(spark)
                self.spark_projectiles.remove(spark_data)
                
    def _check_game_end(self):
        """检查游戏是否结束"""
        # 如果正在等待死亡动画，不重复检查
        if self.death_animation_timer > 0:
            self.death_animation_timer -= 1
            if self.death_animation_timer <= 0:
                # 死亡动画播放完毕，结束回合
                self._end_round(self.pending_winner)
                self.pending_winner = None
            return
        
        # 检查是否有玩家死亡
        if self.player1 and self.player1.is_dead():
            # 进入死亡动画等待状态（约2秒 = 120帧）
            self.death_animation_timer = 120
            self.pending_winner = 2
            self.hud.round_display.show_ko()  # 显示KO
            # 播放KO音效
            get_audio().play_voice('ko')
        elif self.player2 and self.player2.is_dead():
            # 进入死亡动画等待状态
            self.death_animation_timer = 120
            self.pending_winner = 1
            self.hud.round_display.show_ko()  # 显示KO
            # 播放KO音效
            get_audio().play_voice('ko')
        elif self.hud.timer.is_time_up():
            # 时间到，血量多的获胜
            if self.player1.health > self.player2.health:
                self._end_round(1)
            elif self.player2.health > self.player1.health:
                self._end_round(2)
            else:
                # 平局，重新开局
                self._start_round()
                
    def _play_countdown_sound(self):
        """播放倒计时音效（最后10秒）"""
        if self.hud.timer.time <= 10 and self.hud.timer.time > 0:
            # 每秒播放一次提示音
            if self.hud.timer.frame_count == 0:
                get_audio().play_ui('select')
                
    def _end_round(self, winner):
        """结束回合"""
        # 重置死亡动画计时器
        self.death_animation_timer = 0
        self.pending_winner = None
        
        self.hud.add_round_win(winner)
        
        # 检查是否比赛结束
        if self.hud.p1_rounds >= 2 or self.hud.p2_rounds >= 2:
            self.game_over_menu.set_winner(winner)
            self.game_state = "GAMEOVER"
        else:
            # 开始下一回合
            self.round += 1
            pygame.time.wait(2000)  # 等待2秒
            self._start_round()
            
    def _update_pause(self):
        """更新暂停菜单"""
        result = self.pause_menu.update()
        
        if result == 0:  # Resume
            self.game_state = "GAME"
        elif result == 1:  # Restart
            self._start_game()
            self.game_state = "GAME"
        elif result == 2:  # Main Menu
            get_audio().play_bgm('celtic_main_menu_music.mp3')
            self.game_state = "MENU"
            
    def _update_gameover(self):
        """更新游戏结束菜单"""
        # 播放菜单BGM（如果没有播放）
        get_audio().play_bgm('celtic_main_menu_music.mp3')
        
        result = self.game_over_menu.update()
        
        if result == 0:  # Rematch
            get_audio().stop_bgm()
            self._start_game()
            self.game_state = "GAME"
        elif result == 1:  # Main Menu
            self.game_state = "MENU"
            
    def _start_game(self):
        """开始游戏"""
        self.round = 1
        self.hud.p1_rounds = 0
        self.hud.p2_rounds = 0
        self.death_animation_timer = 0
        self.pending_winner = None
        
        # 播放战斗BGM（循环）
        get_audio().play_bgm('viking_battle_song_female_vocals.mp3', loops=-1, fade_ms=1000)
        
        self._start_round()
        
    def _start_round(self):
        """开始回合"""
        # 重置死亡动画计时器
        self.death_animation_timer = 0
        self.pending_winner = None
        
        # 清除旧角色
        self.physics_world = PhysicsWorld(GROUND_Y)
        
        # 创建玩家1（左侧）
        self.player1 = BaseCharacter(1, 300, 400, "Player 1")
        self.physics_world.add_body(self.player1.physics)
        
        # 创建玩家2（右侧）
        self.player2 = BaseCharacter(2, 900, 400, "Player 2")
        self.physics_world.add_body(self.player2.physics)
        
        # 设置AI
        if self.game_mode == "1PvsCPU":
            if self.ai_difficulty == "EASY":
                self.ai = EasyAI(self.player2)
            elif self.ai_difficulty == "HARD":
                self.ai = HardAI(self.player2)
            else:
                self.ai = NormalAI(self.player2)
            self.ai.set_target(self.player1)
            # 设置Player2为AI控制模式
            self.player2.input_handler.set_ai_control(True)
        else:
            self.ai = None
            # 确保Player2为玩家控制模式
            if self.player2:
                self.player2.input_handler.set_ai_control(False)
            
        # 重置HUD
        self.hud.reset()
        self.effects.clear()
        self.spark_projectiles.clear()  # 清空火花飞行道具
        
        # 显示回合开始
        self.hud.round_display.show_round_start(self.round)
        
        # 播放回合开始音效
        get_audio().play_ui('confirm')
        
        # 确保战斗BGM正在播放（如果不是第一回合，继续播放）
        if self.round > 1:
            get_audio().play_bgm('viking_battle_song_female_vocals.mp3', loops=-1, fade_ms=500)
        
    def _draw(self):
        """绘制"""
        if self.game_state == "MENU":
            self.main_menu.draw(self.screen)
        elif self.game_state == "SELECT":
            self.char_select_menu.draw(self.screen)
        elif self.game_state in ["GAME", "PAUSE"]:
            self._draw_game()
            if self.game_state == "PAUSE":
                self.pause_menu.draw(self.screen)
        elif self.game_state == "GAMEOVER":
            self._draw_game()
            self.game_over_menu.draw(self.screen)
            
    def _draw_game(self):
        """绘制游戏画面"""
        # 计算屏幕震动偏移
        import random
        shake_x = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        shake_y = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        
        # 先清空屏幕（防止残影）
        self.screen.fill((30, 40, 60))
        
        # 如果没有震动，正常绘制
        if shake_x == 0 and shake_y == 0:
            self._draw_game_content(self.screen)
        else:
            # 有震动时，先绘制到一个临时surface，再偏移绘制
            game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            game_surface.fill((30, 40, 60))  # 临时surface也要填充背景
            self._draw_game_content(game_surface)
            self.screen.blit(game_surface, (shake_x, shake_y))
            
    def _draw_game_content(self, surface):
        """绘制游戏内容到指定surface"""
        # 背景
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((30, 40, 60))
        
        # 不绘制额外的地面，让背景自然呈现
        # （如果需要，可以在这里添加其他地面特效）
        
        # 绘制特效（在角色下方）
        self.effects.draw(surface)
        
        # 绘制角色
        if self.player1:
            self.player1.draw(surface)
        if self.player2:
            self.player2.draw(surface)
            
        # 绘制HUD
        self.hud.draw(surface)
        
        # 绘制操作说明（在角色旁边）
        self._draw_key_hints(surface)
        
        # 绘制操作说明
        self._draw_controls_on_surface(surface)
        
    def _draw_key_hints(self, surface):
        """在角色旁边绘制按键提示"""
        # 玩家1的按键提示（左侧）
        if self.player1:
            x = self.player1.physics.x - 70
            y = self.player1.physics.y - 70
            
            hints = [
                ("W", "Jump"), ("A", "Left"), ("S", "Down"), ("D", "Right"),
                ("U", "LP"), ("I", "HP"),
                ("J", "LK"), ("K", "HK")
            ]
            
            for i, (key, action) in enumerate(hints):
                row = i // 2
                col = i % 2
                text = f"{key}:{action}"
                font = pygame.font.SysFont(None, 16)
                # 粗描边（多方向）
                shadow = font.render(text, True, (0, 0, 0))
                for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1), (0,-1), (0,1), (-1,0), (1,0), (2,0), (-2,0), (0,2), (0,-2)]:
                    surface.blit(shadow, (x + col * 55 + dx, y + row * 18 + dy))
                # 主文字
                s = font.render(text, True, WHITE)
                surface.blit(s, (x + col * 55, y + row * 18))
        
        # 玩家2的按键提示（右侧）
        if self.player2:
            x = self.player2.physics.x + 85
            y = self.player2.physics.y - 70
            
            hints = [
                ("Up", "Jump"), ("Lt", "Left"), ("Dn", "Down"), ("Rt", "Right"),
                ("1", "LP"), ("2", "HP"),
                ("4", "LK"), ("5", "HK")
            ]
            
            for i, (key, action) in enumerate(hints):
                row = i // 2
                col = i % 2
                text = f"{key}:{action}"
                font = pygame.font.SysFont(None, 16)
                # 粗描边（多方向）
                shadow = font.render(text, True, (0, 0, 0))
                for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1), (0,-1), (0,1), (-1,0), (1,0), (2,0), (-2,0), (0,2), (0,-2)]:
                    surface.blit(shadow, (x + col * 55 + dx, y + row * 18 + dy))
                # 主文字
                s = font.render(text, True, WHITE)
                surface.blit(s, (x + col * 55, y + row * 18))
        
    def _draw_controls_on_surface(self, surface):
        """在指定surface上绘制底部操作说明"""
        # 点击窗口提示 - 使用橙色更醒目
        # 点击窗口提示
        hint_font = pygame.font.SysFont(None, 26, bold=True)
        hint_text = "CLICK GAME WINDOW TO START"
        hint = hint_font.render(hint_text, True, (255, 140, 0))
        surface.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT - 30))
        
        # 玩家1操作说明
        font = pygame.font.SysFont(None, 18)
        p1_text = "P1: WASD Move  U/I Punch  J/K Kick  Ctrl Block"
        s = font.render(p1_text, True, WHITE)
        surface.blit(s, (10, SCREEN_HEIGHT - 80))
            
        # 玩家2操作说明
        p2_text = "P2: Arrows Move  1/2 Punch  4/5 Kick  RCtrl Block"
        s = font.render(p2_text, True, WHITE)
        surface.blit(s, (SCREEN_WIDTH - 380, SCREEN_HEIGHT - 80))
        
    def _draw_controls(self):
        """绘制操作说明（兼容旧代码）"""
        self._draw_controls_on_surface(self.screen)


def main():
    """主函数"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
