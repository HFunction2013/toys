#!/usr/bin/env python3
"""
跨平台终端贪吃蛇游戏
支持 Windows (windows-curses) 和 Unix-like 系统
"""

import curses
import random
import sys
import time

# 尝试导入windows兼容模块
try:
    import curses
except ImportError:
    if sys.platform == 'win32':
        print("Windows系统需要安装windows-curses: pip install windows-curses")
        sys.exit(1)

class SnakeGame:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        self.height -= 1  # 留一行给状态栏
        
        # 游戏参数
        self.snake = [(self.height // 2, self.width // 2)]
        self.direction = curses.KEY_RIGHT
        self.next_direction = curses.KEY_RIGHT
        self.food = None
        self.score = 0
        self.speed = 0.1  # 初始速度(秒)
        
        # 颜色定义
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_YELLOW, -1)  # 蛇 - 黄色
        curses.init_pair(2, curses.COLOR_RED, -1)     # 食物 - 红色
        curses.init_pair(3, curses.COLOR_BLUE, -1)    # 边界 - 蓝色
        curses.init_pair(4, curses.COLOR_WHITE, -1)   # 文字 - 白色
        
        # 游戏状态
        self.game_over = False
        self.paused = False
        
        # 设置键盘响应
        self.stdscr.nodelay(True)  # 非阻塞输入
        self.stdscr.keypad(True)
        curses.curs_set(0)  # 隐藏光标
        
    def draw_border(self):
        """绘制蓝色边界"""
        border_color = curses.color_pair(3)
        
        # 上下边界
        for x in range(self.width):
            try:
                self.stdscr.addch(0, x, '=', border_color)
                self.stdscr.addch(self.height - 1, x, '=', border_color)
            except curses.error:
                pass
        
        # 左右边界
        for y in range(self.height):
            try:
                self.stdscr.addch(y, 0, '|', border_color)
                self.stdscr.addch(y, self.width - 1, '|', border_color)
            except curses.error:
                pass
        
        # 四个角
        try:
            self.stdscr.addch(0, 0, '+', border_color)
            self.stdscr.addch(0, self.width - 1, '+', border_color)
            self.stdscr.addch(self.height - 1, 0, '+', border_color)
            self.stdscr.addch(self.height - 1, self.width - 1, '+', border_color)
        except curses.error:
            pass
    
    def spawn_food(self):
        """生成食物"""
        while True:
            y = random.randint(1, self.height - 2)
            x = random.randint(1, self.width - 2)
            if (y, x) not in self.snake:
                self.food = (y, x)
                break
    
    def draw_snake(self):
        """绘制蛇"""
        snake_color = curses.color_pair(1)
        for i, segment in enumerate(self.snake):
            y, x = segment
            try:
                # 蛇头用不同字符
                if i == 0:
                    self.stdscr.addch(y, x, 'O', snake_color)
                else:
                    self.stdscr.addch(y, x, 'o', snake_color)
            except curses.error:
                pass
    
    def draw_food(self):
        """绘制食物"""
        if self.food:
            y, x = self.food
            try:
                self.stdscr.addch(y, x, '*', curses.color_pair(2))
            except curses.error:
                pass
    
    def draw_status(self):
        """绘制状态栏"""
        status_color = curses.color_pair(4)
        status = f" Score: {self.score} | Speed: {self.speed:.2f}s | [空格]暂停 [Q]退出 "
        try:
            self.stdscr.addstr(self.height, 0, status, status_color)
            self.stdscr.clrtoeol()
        except curses.error:
            pass
    
    def move_snake(self):
        """移动蛇"""
        head_y, head_x = self.snake[0]
        
        # 根据方向计算新头部位置
        if self.direction == curses.KEY_UP:
            new_head = (head_y - 1, head_x)
        elif self.direction == curses.KEY_DOWN:
            new_head = (head_y + 1, head_x)
        elif self.direction == curses.KEY_LEFT:
            new_head = (head_y, head_x - 1)
        elif self.direction == curses.KEY_RIGHT:
            new_head = (head_y, head_x + 1)
        else:
            return
        
        # 检查是否撞墙
        if (new_head[0] <= 0 or new_head[0] >= self.height - 1 or
            new_head[1] <= 0 or new_head[1] >= self.width - 1):
            self.game_over = True
            return
        
        # 检查是否撞到自己
        if new_head in self.snake:
            self.game_over = True
            return
        
        # 移动蛇
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            self.score += 10
            # 加速
            if self.speed > 0.05:
                self.speed -= 0.005
            self.spawn_food()
        else:
            self.snake.pop()  # 移除尾部
    
    def handle_input(self):
        """处理键盘输入"""
        try:
            key = self.stdscr.getch()
        except curses.error:
            return
        
        if key == ord(' '):  # 空格键暂停
            self.paused = not self.paused
        elif key == ord('q') or key == ord('Q'):  # 退出
            self.game_over = True
        elif key == ord('p') or key == ord('P'):  # 暂停/继续
            self.paused = not self.paused
        elif key == curses.KEY_UP:
            if self.direction != curses.KEY_DOWN:
                self.next_direction = curses.KEY_UP
        elif key == curses.KEY_DOWN:
            if self.direction != curses.KEY_UP:
                self.next_direction = curses.KEY_DOWN
        elif key == curses.KEY_LEFT:
            if self.direction != curses.KEY_RIGHT:
                self.next_direction = curses.KEY_LEFT
        elif key == curses.KEY_RIGHT:
            if self.direction != curses.KEY_LEFT:
                self.next_direction = curses.KEY_RIGHT
    
    def show_game_over(self):
        """显示游戏结束画面"""
        self.stdscr.clear()
        
        # 居中显示游戏结束信息
        center_y = self.height // 2
        center_x = self.width // 2
        
        messages = [
            "游戏结束!",
            f"最终得分: {self.score}",
            "",
            "按 R 重新开始, 按 Q 退出"
        ]
        
        for i, msg in enumerate(messages):
            x = center_x - len(msg) // 2
            y = center_y - len(messages) // 2 + i
            try:
                self.stdscr.addstr(y, x, msg, curses.color_pair(4))
            except curses.error:
                pass
        
        self.stdscr.refresh()
        
        # 等待用户输入
        while True:
            try:
                key = self.stdscr.getch()
            except curses.error:
                continue
                
            if key == ord('r') or key == ord('R'):
                return True  # 重新开始
            elif key == ord('q') or key == ord('Q'):
                return False  # 退出
    
    def run(self):
        """运行游戏主循环"""
        # 初始化游戏
        self.spawn_food()
        
        while not self.game_over:
            # 清屏
            self.stdscr.clear()
            
            # 绘制游戏元素
            self.draw_border()
            self.draw_snake()
            self.draw_food()
            self.draw_status()
            
            # 处理输入
            self.handle_input()
            
            # 如果暂停，显示暂停信息
            if self.paused:
                pause_msg = "暂停中... 按空格继续"
                x = self.width // 2 - len(pause_msg) // 2
                try:
                    self.stdscr.addstr(self.height // 2, x, pause_msg, curses.color_pair(4))
                except curses.error:
                    pass
            else:
                # 更新方向
                self.direction = self.next_direction
                # 移动蛇
                self.move_snake()
            
            # 刷新屏幕
            self.stdscr.refresh()
            
            # 控制游戏速度
            time.sleep(self.speed)
        
        # 游戏结束
        return self.show_game_over()

def main(stdscr):
    """主函数"""
    # 检查终端大小
    height, width = stdscr.getmaxyx()
    if height < 15 or width < 40:
        stdscr.clear()
        msg = "终端窗口太小! 请调整到至少 40x15"
        try:
            stdscr.addstr(height // 2, max(0, width // 2 - len(msg) // 2), msg)
            stdscr.refresh()
            stdscr.getch()
        except curses.error:
            pass
        return
    
    # 游戏主循环
    while True:
        game = SnakeGame(stdscr)
        restart = game.run()
        if not restart:
            break

if __name__ == "__main__":
    # 检查是否在Windows上
    if sys.platform == 'win32':
        try:
            import windows_curses
        except ImportError:
            print("Windows系统需要安装windows-curses: pip install windows-curses")
            sys.exit(1)
    
    # 运行游戏
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\n游戏已退出")
    except Exception as e:
        print(f"\n游戏发生错误: {e}")
