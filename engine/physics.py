"""
物理系统 - 碰撞检测、移动处理
"""

import pygame
from config import HitboxType


class Rectangle:
    """矩形碰撞框"""
    def __init__(self, x, y, width, height, box_type=HitboxType.HITBOX):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.box_type = box_type
        self.active = True  # 是否激活
        
    def get_rect(self):
        """获取Pygame Rect对象"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def intersects(self, other):
        """检测与另一个矩形是否相交"""
        if not self.active or not other.active:
            return False
        return self.get_rect().colliderect(other.get_rect())
        
    def center(self):
        """获取中心点"""
        return (self.x + self.width / 2, self.y + self.height / 2)


class PhysicsBody:
    """物理体 - 包含位置和碰撞框信息"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.vx = 0  # 水平速度
        self.vy = 0  # 垂直速度
        self.on_ground = False
        self.facing_right = True  # 朝向
        
        # 碰撞框
        self.hitboxes = {}  # {type: [Rectangle, ...]}
        
    def set_position(self, x, y):
        """设置位置"""
        dx = x - self.x
        dy = y - self.y
        self.x = x
        self.y = y
        
        # 更新所有碰撞框位置
        for box_list in self.hitboxes.values():
            for box in box_list:
                box.x += dx
                box.y += dy
                
    def move(self, dx, dy):
        """相对移动"""
        self.x += dx
        self.y += dy
        
        for box_list in self.hitboxes.values():
            for box in box_list:
                box.x += dx
                box.y += dy
                
    def set_velocity(self, vx, vy):
        """设置速度"""
        self.vx = vx
        self.vy = vy
        
    def add_hitbox(self, box_type, rect):
        """添加碰撞框"""
        if box_type not in self.hitboxes:
            self.hitboxes[box_type] = []
        self.hitboxes[box_type].append(rect)
        
    def clear_hitboxes(self, box_type=None):
        """清除碰撞框"""
        if box_type:
            if box_type in self.hitboxes:
                self.hitboxes[box_type] = []
        else:
            self.hitboxes = {}
            
    def get_hitboxes(self, box_type):
        """获取指定类型的碰撞框"""
        return self.hitboxes.get(box_type, [])
        
    def get_bounding_box(self):
        """获取包围盒"""
        return Rectangle(self.x, self.y, self.width, self.height)


class PhysicsWorld:
    """物理世界 - 管理所有物理体"""
    def __init__(self, ground_y):
        self.ground_y = ground_y
        self.bodies = []
        
    def add_body(self, body):
        """添加物理体"""
        self.bodies.append(body)
        
    def remove_body(self, body):
        """移除物理体"""
        if body in self.bodies:
            self.bodies.remove(body)
            
    def update(self, gravity):
        """更新物理"""
        for body in self.bodies:
            # 应用重力
            if not body.on_ground:
                body.vy += gravity
                
            # 应用速度
            body.move(body.vx, body.vy)
            
            # 地面碰撞检测
            if body.y + body.height > self.ground_y:
                body.y = self.ground_y - body.height
                body.vy = 0
                body.on_ground = True
            elif body.y + body.height < self.ground_y:
                body.on_ground = False
                
    def check_collision(self, body1, body2):
        """
        检测两个物理体之间的攻击碰撞
        :return: 碰撞结果字典或None
        """
        # 获取攻击框和受击框
        hurtboxes1 = body1.get_hitboxes(HitboxType.HURTBOX)
        hitboxes1 = body1.get_hitboxes(HitboxType.HITBOX)
        hurtboxes2 = body2.get_hitboxes(HitboxType.HURTBOX)
        hitboxes2 = body2.get_hitboxes(HitboxType.HITBOX)
        
        # 检测 body1 攻击 body2
        for hurtbox in hurtboxes1:
            for hitbox in hitboxes2:
                if hurtbox.intersects(hitbox):
                    return {
                        'attacker': body1,
                        'defender': body2,
                        'hit_point': hurtbox.center()
                    }
                    
        # 检测 body2 攻击 body1
        for hurtbox in hurtboxes2:
            for hitbox in hitboxes1:
                if hurtbox.intersects(hitbox):
                    return {
                        'attacker': body2,
                        'defender': body1,
                        'hit_point': hurtbox.center()
                    }
                    
        return None
        
    def resolve_push(self, body1, body2, min_distance=85):
        """
        处理角色推挤（防止重叠）
        简化版：均摊推开距离，让双方都能正常移动
        """
        pushboxes1 = body1.get_hitboxes(HitboxType.PUSHBOX)
        pushboxes2 = body2.get_hitboxes(HitboxType.PUSHBOX)
        
        if not pushboxes1 or not pushboxes2:
            return
            
        pushbox1 = pushboxes1[0]
        pushbox2 = pushboxes2[0]
        
        if pushbox1.intersects(pushbox2):
            # 计算中心点
            center1 = pushbox1.center()[0]
            center2 = pushbox2.center()[0]
            
            # 计算重叠量
            overlap = min_distance - abs(center1 - center2)
            if overlap > 0:
                # 简单的均摊推开（各承担50%）
                push_amount = overlap / 2
                
                if center1 < center2:
                    body1.move(-push_amount, 0)
                    body2.move(push_amount, 0)
                else:
                    body1.move(push_amount, 0)
                    body2.move(-push_amount, 0)
