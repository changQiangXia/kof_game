"""
拳皇风格格斗游戏 - 全局配置文件
"""

import pygame

# ==================== 窗口设置 ====================
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
GAME_TITLE = "KOF Style Fighter"

# ==================== 颜色定义 ====================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# ==================== 游戏常量 ====================
# 地面高度
GROUND_Y = 580

# 重力加速度
GRAVITY = 0.8

# 角色默认属性
DEFAULT_HEALTH = 1000
DEFAULT_SPEED = 5
DEFAULT_JUMP_FORCE = -15

# 无敌帧数
INVINCIBLE_FRAMES = 30

# 硬直时间（增加反馈感）
HIT_STUN_LIGHT = 20   # 轻攻击硬直
HIT_STUN_MEDIUM = 35  # 中攻击硬直
HIT_STUN_HEAVY = 60   # 重攻击硬直

# 防御硬直
BLOCK_STUN = 20

# 弹反（Perfect Parry）配置
PARRY_WINDOW = 15         # 弹反窗口帧数（攻击判定前N帧内防御可触发）
PARRY_DAMAGE = 50         # 弹反对攻击方造成的伤害
PARRY_KNOCKBACK = 200     # 弹反击退距离（像素）
PARRY_STUN = 40           # 弹反硬直时间（帧）
PARRY_INVINCIBLE = 20     # 弹反成功后短暂无敌时间
PARRY_COOLDOWN = 10       # 弹反冷却时间（帧），约0.17秒

# 特殊技能配置
SKILL_SPARK_METER = 0     # 火花不消耗能量
SKILL_DARK_BOLT_METER = 100    # 暗黑闪电消耗1格
SKILL_FIRE_BOMB_METER = 200    # 火焰爆炸消耗2格
SKILL_LIGHTNING_METER = 300    # 闪电攻击消耗3格

SKILL_SPARK_DAMAGE = 10        # 火花伤害（很低）
SKILL_DARK_BOLT_DAMAGE = 80    # 暗黑闪电伤害
SKILL_FIRE_BOMB_DAMAGE = 150   # 火焰爆炸伤害
SKILL_LIGHTNING_DAMAGE = 250   # 闪电攻击伤害（最高）

SKILL_SPARK_SPEED = 8          # 火花飞行速度
SKILL_SPARK_STUN = 60          # 火花硬直时间（1秒 = 60帧）
SKILL_SPARK_RANGE = 1200       # 火花最大飞行距离（延长至2倍）

# 连招系统
COMBO_WINDOW = 45  # 连招窗口时间（帧）
COMBO_SCALE = 0.1  # 连击伤害递减

# 击中冻结 (Hitstop) 配置
HITSTOP_LIGHT = 3    # 轻攻击冻结帧数
HITSTOP_MEDIUM = 5   # 中攻击冻结帧数
HITSTOP_HEAVY = 8    # 重攻击冻结帧数
HITSTOP_PARRY = 12   # 弹反冻结帧数（双方）
HITSTOP_SKILL = 6    # 技能冻结帧数

# ==================== 输入配置 ====================
# 玩家1按键
P1_KEYS = {
    'LEFT': pygame.K_a,
    'RIGHT': pygame.K_d,
    'UP': pygame.K_w,
    'DOWN': pygame.K_s,
    'LIGHT_PUNCH': pygame.K_u,   # 轻拳
    'HEAVY_PUNCH': pygame.K_i,   # 重拳
    'LIGHT_KICK': pygame.K_j,    # 轻脚
    'HEAVY_KICK': pygame.K_k,    # 重脚
    'BLOCK': pygame.K_LCTRL,     # 防御（左Ctrl）
    'SKILL': pygame.K_SPACE,     # 技能释放（空格）- 原强化攻击
    'SPECIAL': pygame.K_o,       # 特殊技/必杀技
    # 新特殊技能按键
    'SKILL_SPARK': pygame.K_z,         # 火花（远程）
    'SKILL_DARK_BOLT': pygame.K_x,     # 暗黑闪电（1格）
    'SKILL_FIRE_BOMB': pygame.K_c,     # 火焰爆炸（2格）
    'SKILL_LIGHTNING': pygame.K_v,     # 闪电攻击（3格）
}

# 玩家2按键（小键盘 + 键盘字母双方案）
P2_KEYS = {
    'LEFT': pygame.K_LEFT,
    'RIGHT': pygame.K_RIGHT,
    'UP': pygame.K_UP,
    'DOWN': pygame.K_DOWN,
    'LIGHT_PUNCH': pygame.K_KP1,  # 小键盘1 或 5键
    'HEAVY_PUNCH': pygame.K_KP2,  # 小键盘2 或 6键
    'LIGHT_KICK': pygame.K_KP4,   # 小键盘4 或 7键
    'HEAVY_KICK': pygame.K_KP5,   # 小键盘5 或 8键
    'BLOCK': pygame.K_RCTRL,      # 防御（右Ctrl）
    # 新特殊技能按键
    'SKILL_SPARK': pygame.K_KP6,       # 火花（远程）
    'SKILL_DARK_BOLT': pygame.K_KP7,   # 暗黑闪电（1格）
    'SKILL_FIRE_BOMB': pygame.K_KP8,   # 火焰爆炸（2格）
    'SKILL_LIGHTNING': pygame.K_KP9,   # 闪电攻击（3格）
    'SKILL': pygame.K_KP0,        # 技能释放（小键盘0）
    'SPECIAL': pygame.K_KP3,
}

# P2备用按键（方便没有小键盘的用户）
P2_KEYS_ALT = {
    'LEFT': pygame.K_LEFT,
    'RIGHT': pygame.K_RIGHT,
    'UP': pygame.K_UP,
    'DOWN': pygame.K_DOWN,
    'LIGHT_PUNCH': pygame.K_5,    # 主键盘5
    'HEAVY_PUNCH': pygame.K_6,    # 主键盘6
    'LIGHT_KICK': pygame.K_7,     # 主键盘7
    'HEAVY_KICK': pygame.K_8,     # 主键盘8
    'BLOCK': pygame.K_RSHIFT,     # 右Shift防御
    'SKILL': pygame.K_0,          # 技能释放（主键盘0）
    'SPECIAL': pygame.K_9,
}

# ==================== 角色状态枚举 ====================
class FighterState:
    IDLE = "idle"           # 待机
    WALK_FORWARD = "walk_f" # 前进
    WALK_BACK = "walk_b"    # 后退
    CROUCH = "crouch"       # 下蹲
    JUMP = "jump"           # 跳跃
    JUMP_FORWARD = "jump_f" # 前跳
    JUMP_BACK = "jump_b"    # 后跳
    
    # 攻击状态
    LIGHT_PUNCH = "lp"      # 轻拳
    HEAVY_PUNCH = "hp"      # 重拳
    LIGHT_KICK = "lk"       # 轻脚
    HEAVY_KICK = "hk"       # 重脚
    CROUCH_LP = "clp"       # 下蹲轻拳
    CROUCH_HP = "chp"       # 下蹲重拳
    CROUCH_LK = "clk"       # 下蹲轻脚
    CROUCH_HK = "chk"       # 下蹲重脚
    JUMP_PUNCH = "jp"       # 跳拳
    JUMP_KICK = "jk"        # 跳脚
    
    # 特殊技
    SPECIAL_1 = "special_1" # 必杀技1
    SPECIAL_2 = "special_2" # 必杀技2
    ULTIMATE = "ultimate"   # 超必杀
    
    # 新特殊技能
    LIGHTNING_STRIKE = "lightning_strike"  # 闪电攻击（3格）
    FIRE_BOMB = "fire_bomb"                # 火焰爆炸（2格）
    DARK_BOLT = "dark_bolt"                # 暗黑闪电（1格）
    SPARK_PROJECTILE = "spark_projectile"  # 火花远程
    
    # 受击状态
    HIT_STAND = "hit_stand" # 站立受击
    HIT_CROUCH = "hit_crouch" # 下蹲受击
    HIT_AIR = "hit_air"     # 空中受击
    KNOCKDOWN = "knockdown" # 击倒
    GROUND = "ground"       # 倒地
    
    # 防御状态
    BLOCK_STAND = "block_stand" # 站立防御
    BLOCK_CROUCH = "block_crouch" # 下蹲防御
    
    # 其他
    WIN = "win"             # 胜利
    LOSE = "lose"           # 失败
    ENTRANCE = "entrance"   # 入场

# ==================== 攻击属性 ====================
class AttackType:
    LIGHT = "light"         # 轻攻击
    MEDIUM = "medium"       # 中攻击
    HEAVY = "heavy"         # 重攻击
    SPECIAL = "special"     # 特殊技
    ULTIMATE = "ultimate"   # 超必杀

# ==================== 碰撞框类型 ====================
class HitboxType:
    HITBOX = "hitbox"       # 受击框（角色可被攻击的区域）
    HURTBOX = "hurtbox"     # 攻击框（角色攻击的范围）
    PUSHBOX = "pushbox"     # 推挤框（角色碰撞体积）
    THROWBOX = "throwbox"   # 投掷框


# ==================== 音效配置 ====================
# 默认音量 (0.0 - 1.0)
DEFAULT_MASTER_VOLUME = 0.8
DEFAULT_SFX_VOLUME = 1.0
DEFAULT_BGM_VOLUME = 0.6
DEFAULT_VOICE_VOLUME = 1.0

# 音效分类
class SoundCategory:
    HIT = "hit"             # 受击音效
    ATTACK = "attack"       # 攻击音效
    BLOCK = "block"         # 防御音效
    JUMP = "jump"           # 跳跃音效
    SKILL = "skill"         # 技能音效
    UI = "ui"               # UI音效
    VOICE = "voice"         # 人声

# 受击强度映射
class HitIntensity:
    LIGHT = "light"         # 轻攻击 (15-50伤害)
    MEDIUM = "medium"       # 中攻击 (51-80伤害)
    HEAVY = "heavy"         # 重攻击 (81+伤害)
