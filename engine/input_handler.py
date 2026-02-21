"""
输入处理系统 - 处理玩家输入和指令识别
"""

import pygame
from collections import deque
from config import P1_KEYS, P2_KEYS, P2_KEYS_ALT


class InputBuffer:
    """输入缓冲区 - 用于识别连招指令"""
    def __init__(self, max_size=30):
        self.buffer = deque(maxlen=max_size)
        self.frame_count = 0
        
    def update(self, current_input):
        """更新缓冲区"""
        self.frame_count += 1
        # 记录当前帧的输入状态
        self.buffer.append({
            'frame': self.frame_count,
            'input': current_input.copy()
        })
        
    def get_recent_inputs(self, frames=10):
        """获取最近几帧的输入"""
        return list(self.buffer)[-frames:]
        
    def check_command(self, command_sequence, time_window=20):
        """
        检查是否输入了特定指令序列
        :param command_sequence: 指令序列，如 ['down', 'down_forward', 'forward', 'punch']
        :param time_window: 时间窗口（帧）
        :return: 是否匹配
        """
        recent = self.get_recent_inputs(time_window)
        cmd_idx = 0
        
        for input_data in recent:
            if cmd_idx < len(command_sequence):
                if command_sequence[cmd_idx] in input_data['input']:
                    cmd_idx += 1
                    
        return cmd_idx >= len(command_sequence)


class InputHandler:
    """输入处理器"""
    def __init__(self, player_id=1):
        self.player_id = player_id
        self.keys = P1_KEYS if player_id == 1 else P2_KEYS
        self.keys_alt = None if player_id == 1 else P2_KEYS_ALT  # P2有备用按键
        self.buffer = InputBuffer()
        
        # 当前输入状态
        self.current_input = set()
        self.previous_input = set()
        
        # AI输入（用于AI控制时）
        self.ai_input = set()
        self.ai_controlled = False  # 是否由AI控制
        
        # 方向状态
        self.direction = 'neutral'
        
        # 朝向（由外部更新）
        self.facing_right = player_id == 1
        
    def update(self):
        """更新输入状态"""
        keys = pygame.key.get_pressed()
        
        self.previous_input = self.current_input.copy()
        self.current_input = set()
        
        # 如果由AI控制，使用AI输入（键盘输入被忽略）
        if self.ai_controlled:
            self.current_input = self.ai_input.copy()
            self.ai_input.clear()  # 消费掉AI输入
        else:
            # 检测主方案按键
            for action, key_code in self.keys.items():
                if keys[key_code]:
                    self.current_input.add(action)
            
            # 检测备用方案按键（P2）
            if self.keys_alt:
                for action, key_code in self.keys_alt.items():
                    if keys[key_code]:
                        self.current_input.add(action)
        
        # 更新方向
        self._update_direction()
        
        # 更新输入缓冲区
        direction_and_actions = self.current_input.copy()
        direction_and_actions.add(self.direction)
        self.buffer.update(direction_and_actions)
        
    def set_ai_control(self, enabled):
        """设置是否由AI控制"""
        self.ai_controlled = enabled
        
    def set_ai_input(self, action):
        """设置AI输入（AI调用此方法）"""
        self.ai_input.add(action)
        
    def _update_direction(self):
        """更新方向状态"""
        up = 'UP' in self.current_input
        down = 'DOWN' in self.current_input
        left = 'LEFT' in self.current_input
        right = 'RIGHT' in self.current_input
        
        # 根据朝向调整前后
        forward = right if self.facing_right else left
        back = left if self.facing_right else right
        
        if up and forward:
            self.direction = 'up_forward'
        elif up and back:
            self.direction = 'up_back'
        elif down and forward:
            self.direction = 'down_forward'
        elif down and back:
            self.direction = 'down_back'
        elif up:
            self.direction = 'up'
        elif down:
            self.direction = 'down'
        elif forward:
            self.direction = 'forward'
        elif back:
            self.direction = 'back'
        else:
            self.direction = 'neutral'
            
    def is_pressed(self, action):
        """检查按键是否按下"""
        return action in self.current_input
        
    def is_just_pressed(self, action):
        """检查按键是否刚按下"""
        return action in self.current_input and action not in self.previous_input
        
    def is_just_released(self, action):
        """检查按键是否刚释放"""
        return action not in self.current_input and action in self.previous_input
        
    def get_direction(self):
        """获取当前方向"""
        return self.direction
        
    def is_moving_forward(self):
        """是否向前移动"""
        return self.direction == 'forward'
        
    def is_moving_back(self):
        """是否向后移动"""
        return self.direction == 'back'
        
    def is_crouching(self):
        """是否下蹲"""
        return 'down' in self.direction
        
    def is_jumping(self):
        """是否跳跃"""
        return 'up' in self.direction
        
    def check_special_command(self, command_name):
        """
        检查特殊指令
        常见指令：
        - 波动拳 (Hadoken): ↓ ↘ → + 拳
        - 升龙拳 (Shoryuken): → ↓ ↘ + 拳
        - 旋风脚 (Tatsumaki): ↓ ↙ ← + 脚
        """
        commands = {
            'hadoken': ['down', 'down_forward', 'forward', 'LIGHT_PUNCH'],
            'shoryuken': ['forward', 'down', 'down_forward', 'LIGHT_PUNCH'],
            'tatsumaki': ['down', 'down_back', 'back', 'LIGHT_KICK'],
        }
        
        if command_name in commands:
            return self.buffer.check_command(commands[command_name])
        return False
