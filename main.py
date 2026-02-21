#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拳皇风格格斗游戏 - 主入口

运行方式:
    python main.py

操作说明:
    玩家1 (左侧):
        - 移动: WASD
        - 轻拳: U
        - 重拳: I
        - 轻脚: J
        - 重脚: K
        - 特殊技: O (需要输入指令)
        
    玩家2 (右侧):
        - 移动: 方向键
        - 轻拳: 小键盘 1
        - 重拳: 小键盘 2
        - 轻脚: 小键盘 4
        - 重脚: 小键盘 5
        - 特殊技: 小键盘 3
        
    特殊技指令:
        - 波动拳 (Hadoken): ↓ ↘ → + 拳
        - 升龙拳 (Shoryuken): → ↓ ↘ + 拳
        - 旋风脚 (Tatsumaki): ↓ ↙ ← + 脚
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.game import main

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n游戏已退出")
    except Exception as e:
        print(f"游戏发生错误: {e}")
        import traceback
        traceback.print_exc()
