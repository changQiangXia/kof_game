"""
招式数据定义
"""

# ==================== 基础攻击数据 ====================
LIGHT_PUNCH_DATA = {
    'name': '轻拳',
    'damage': 30,
    'startup': 3,      # 起手帧
    'active': 4,       # 持续帧
    'recovery': 8,     # 收招帧
    'hit_stun': 10,
    'block_stun': 8,
    'hitbox': {
        'x': 50, 'y': 30, 'w': 50, 'h': 30
    },
    'knockback': 2,
    'knockdown': False,
}

HEAVY_PUNCH_DATA = {
    'name': '重拳',
    'damage': 80,
    'startup': 8,
    'active': 6,
    'recovery': 16,
    'hit_stun': 20,
    'block_stun': 15,
    'hitbox': {
        'x': 50, 'y': 20, 'w': 60, 'h': 40
    },
    'knockback': 8,
    'knockdown': False,
}

LIGHT_KICK_DATA = {
    'name': '轻脚',
    'damage': 40,
    'startup': 4,
    'active': 5,
    'recovery': 9,
    'hit_stun': 12,
    'block_stun': 10,
    'hitbox': {
        'x': 50, 'y': 70, 'w': 60, 'h': 30
    },
    'knockback': 3,
    'knockdown': False,
}

HEAVY_KICK_DATA = {
    'name': '重脚',
    'damage': 100,
    'startup': 10,
    'active': 8,
    'recovery': 17,
    'hit_stun': 25,
    'block_stun': 20,
    'hitbox': {
        'x': 40, 'y': 60, 'w': 70, 'h': 50
    },
    'knockback': 12,
    'knockdown': True,
}

# 下蹲攻击
CROUCH_LIGHT_PUNCH_DATA = {
    'name': '下蹲轻拳',
    'damage': 25,
    'startup': 3,
    'active': 3,
    'recovery': 9,
    'hit_stun': 9,
    'block_stun': 7,
    'hitbox': {
        'x': 50, 'y': 70, 'w': 50, 'h': 30
    },
    'knockback': 1,
    'knockdown': False,
}

CROUCH_HEAVY_PUNCH_DATA = {
    'name': '下蹲重拳',
    'damage': 70,
    'startup': 7,
    'active': 5,
    'recovery': 18,
    'hit_stun': 18,
    'block_stun': 14,
    'hitbox': {
        'x': 50, 'y': 60, 'w': 60, 'h': 40
    },
    'knockback': 6,
    'knockdown': False,
}

CROUCH_LIGHT_KICK_DATA = {
    'name': '下蹲轻脚',
    'damage': 35,
    'startup': 4,
    'active': 4,
    'recovery': 10,
    'hit_stun': 11,
    'block_stun': 9,
    'hitbox': {
        'x': 50, 'y': 90, 'w': 60, 'h': 20
    },
    'knockback': 2,
    'knockdown': False,
}

CROUCH_HEAVY_KICK_DATA = {
    'name': '扫腿',
    'damage': 90,
    'startup': 9,
    'active': 6,
    'recovery': 25,
    'hit_stun': 22,
    'block_stun': 18,
    'hitbox': {
        'x': 50, 'y': 80, 'w': 70, 'h': 30
    },
    'knockback': 10,
    'knockdown': True,
}

# 跳跃攻击
JUMP_PUNCH_DATA = {
    'name': '跳拳',
    'damage': 60,
    'startup': 4,
    'active': 20,
    'recovery': 0,  # 空中没有收招
    'hit_stun': 15,
    'block_stun': 12,
    'hitbox': {
        'x': 50, 'y': 30, 'w': 50, 'h': 40
    },
    'knockback': 5,
    'knockdown': False,
}

JUMP_KICK_DATA = {
    'name': '跳脚',
    'damage': 70,
    'startup': 5,
    'active': 20,
    'recovery': 0,
    'hit_stun': 18,
    'block_stun': 14,
    'hitbox': {
        'x': 50, 'y': 60, 'w': 60, 'h': 50
    },
    'knockback': 7,
    'knockdown': False,
}

# ==================== 特殊技数据 ====================
HADOKEN_DATA = {
    'name': '波动拳',
    'damage': 80,
    'startup': 12,
    'active': 0,  # 飞行道具
    'recovery': 30,
    'hit_stun': 20,
    'block_stun': 16,
    'knockback': 8,
    'knockdown': False,
    'projectile': True,
    'projectile_speed': 8,
}

SHORYUKEN_DATA = {
    'name': '升龙拳',
    'damage': 120,
    'startup': 3,  # 快速起手
    'active': 12,
    'recovery': 35,
    'hit_stun': 30,
    'block_stun': 25,
    'knockback': 15,
    'knockdown': True,
    'invincible_startup': True,  # 起手无敌
}

TATSUMAKI_DATA = {
    'name': '旋风脚',
    'damage': 100,
    'startup': 8,
    'active': 30,
    'recovery': 20,
    'hit_stun': 25,
    'block_stun': 20,
    'knockback': 12,
    'knockdown': True,
    'forward_move': True,  # 向前移动
}

# ==================== 超必杀技数据 ====================
SUPER_HADOKEN_DATA = {
    'name': '超级波动拳',
    'damage': 250,
    'startup': 15,
    'active': 0,
    'recovery': 40,
    'hit_stun': 40,
    'block_stun': 35,
    'knockback': 20,
    'knockdown': True,
    'projectile': True,
    'projectile_speed': 12,
    'super_freeze': 30,  # 超必杀冻结时间
}

SHIN_SHORYUKEN_DATA = {
    'name': '真·升龙拳',
    'damage': 300,
    'startup': 5,
    'active': 20,
    'recovery': 45,
    'hit_stun': 50,
    'block_stun': 40,
    'knockback': 25,
    'knockdown': True,
    'invincible_startup': True,
    'super_freeze': 30,
}

# ==================== 连招数据 ====================
COMBOS = {
    'target_combo': {
        'name': '目押连击',
        'sequence': ['LP', 'LP', 'LK'],
        'damage_scale': [1.0, 1.0, 0.9],
    },
    'jump_in_combo': {
        'name': '跳入连击',
        'sequence': ['JP', 'HP', 'HK'],
        'damage_scale': [1.0, 0.9, 0.8],
    },
    'special_cancel': {
        'name': '必杀取消',
        'sequence': ['HP', 'SPECIAL'],
        'damage_scale': [1.0, 0.8],
    },
}

# ==================== 角色属性数据 ====================
CHARACTER_STATS = {
    'balanced': {
        'health': 1000,
        'speed': 5,
        'jump_force': -15,
        'description': '平衡型',
    },
    'power': {
        'health': 1200,
        'speed': 4,
        'jump_force': -14,
        'description': '力量型 - 高血量，慢速度',
    },
    'speed': {
        'health': 850,
        'speed': 7,
        'jump_force': -17,
        'description': '速度型 - 低血量，快速度',
    },
    'technical': {
        'health': 950,
        'speed': 5.5,
        'jump_force': -15,
        'description': '技巧型 - 平衡但有特殊机制',
    },
}
