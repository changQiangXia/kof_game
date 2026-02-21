"""
状态机系统 - 管理角色的各种状态转换
"""

from enum import Enum, auto


class State:
    """状态基类"""
    def __init__(self, name, duration=-1, can_interrupt=True):
        self.name = name
        self.duration = duration  # 状态持续时间（帧），-1表示无限
        self.can_interrupt = can_interrupt  # 是否可以被打断
        self.current_frame = 0
        
    def on_enter(self, character):
        """进入状态时调用"""
        self.current_frame = 0
        
    def on_update(self, character):
        """每帧更新"""
        self.current_frame += 1
        
    def on_exit(self, character):
        """退出状态时调用"""
        pass
        
    def is_finished(self):
        """检查状态是否结束"""
        return self.duration > 0 and self.current_frame >= self.duration


class StateMachine:
    """状态机管理器"""
    def __init__(self):
        self.states = {}
        self.current_state = None
        self.previous_state = None
        self.owner = None
        self.hitstop_pause = False  # 击中冻结暂停标志
        
    def set_owner(self, owner):
        """设置状态机的拥有者（角色）"""
        self.owner = owner
        
    def register_state(self, state):
        """注册状态"""
        self.states[state.name] = state
        
    def change_state(self, state_name, force=False):
        """
        切换状态
        :param state_name: 目标状态名
        :param force: 是否强制切换（无视can_interrupt）
        :return: 是否切换成功
        """
        if state_name not in self.states:
            return False
            
        new_state = self.states[state_name]
        
        # 检查是否可以打断当前状态
        if self.current_state and not force:
            if not self.current_state.can_interrupt and not self.current_state.is_finished():
                return False
                
        # 执行状态切换
        if self.current_state:
            self.current_state.on_exit(self.owner)
            
        self.previous_state = self.current_state
        self.current_state = new_state
        self.current_state.on_enter(self.owner)
        
        return True
        
    def update(self):
        """更新状态机"""
        # 击中冻结期间暂停更新
        if self.hitstop_pause:
            return
            
        if self.current_state:
            self.current_state.on_update(self.owner)
            
            # 检查状态是否自然结束
            if self.current_state.is_finished():
                self._on_state_finished()
                
    def _on_state_finished(self):
        """状态自然结束时的处理"""
        # 默认回到待机状态
        if self.owner and hasattr(self.owner, 'return_to_idle'):
            self.owner.return_to_idle()
            
    def get_current_state_name(self):
        """获取当前状态名"""
        return self.current_state.name if self.current_state else None
        
    def is_in_state(self, state_name):
        """检查是否处于指定状态"""
        return self.current_state and self.current_state.name == state_name
        
    def get_state_frame(self):
        """获取当前状态的帧数"""
        return self.current_state.current_frame if self.current_state else 0


class FighterStateImpl(State):
    """格斗家状态实现"""
    def __init__(self, name, duration=-1, can_interrupt=True, 
                 is_attack=False, is_block=False, is_hit=False):
        super().__init__(name, duration, can_interrupt)
        self.is_attack = is_attack      # 是否是攻击状态
        self.is_block = is_block        # 是否是防御状态
        self.is_hit = is_hit            # 是否是受击状态
        self.hit_frames = []            # 攻击生效的帧范围 [(start, end, damage, hitbox)]
        
    def on_enter(self, character):
        """进入状态时重置命中标志"""
        super().on_enter(character)
        # 重置所有攻击判定帧的命中标志
        for hit_frame in self.hit_frames:
            hit_frame['has_hit'] = False
        
    def add_hit_frame(self, start_frame, end_frame, damage, hitbox_data):
        """添加攻击判定帧"""
        self.hit_frames.append({
            'start': start_frame,
            'end': end_frame,
            'damage': damage,
            'hitbox': hitbox_data,
            'has_hit': False  # 是否已命中（每段攻击只命中一次）
        })
        
    def get_active_hitbox(self):
        """获取当前帧的攻击判定框"""
        for hit_frame in self.hit_frames:
            if hit_frame['start'] <= self.current_frame <= hit_frame['end']:
                if not hit_frame['has_hit']:
                    return hit_frame
        return None
        
    def mark_hit_connected(self):
        """标记攻击已命中"""
        for hit_frame in self.hit_frames:
            if hit_frame['start'] <= self.current_frame <= hit_frame['end']:
                hit_frame['has_hit'] = True
                break
