import pyautogui
import time
import random
from datetime import datetime
import threading
from pynput import keyboard
import sys


class WenshuCaveAutoBot:
    def __init__(self):
        # 初始化参数
        self.running = False
        self.stop_flag = False
        self.cycle_count = 0
        self.max_cycles = 10  # 最大循环次数
        self.current_state = "等待开始"

        # 技能按键配置（根据游戏实际设置调整）
        self.skill_keys = {
            'main_skill': '1',  # 主要攻击技能
            'aoe_skill': '2',  # 范围技能
            'buff_skill': '3',  # 增益技能
            'heal_potion': '4',  # 恢复药水
            'mount': 'T',  # 坐骑
            'auto_attack': '`'  # 自动攻击
        }

        # 副本坐标预设（需要根据实际屏幕分辨率调整）
        self.positions = {
            'enter_dungeon': (100, 200),  # 进入副本按钮
            'start_challenge': (150, 250),  # 开始挑战
            'exit_dungeon': (1800, 50),  # 退出副本
            'confirm_exit': (950, 550),  # 确认退出
            'accept_reward': (960, 600),  # 领取奖励
            'center_screen': (960, 540)  # 屏幕中心
        }

        # 颜色检测点（用于状态判断）
        self.check_colors = {
            'dungeon_entrance': (255, 255, 255),  # 副本入口标志颜色
            'boss_hp_bar': (255, 50, 50),  # BOSS血条颜色
            'reward_available': (255, 215, 0)  # 奖励可领取颜色
        }

    def log(self, message):
        """日志记录"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")

    def random_delay(self, base=0.5, variation=0.3):
        """随机延迟，模拟人工操作"""
        delay = base + random.uniform(-variation, variation)
        time.sleep(max(delay, 0.1))

    def press_key(self, key, press_time=0.1):
        """按键操作"""
        pyautogui.keyDown(key)
        time.sleep(press_time)
        pyautogui.keyUp(key)
        self.random_delay(0.2, 0.1)

    def click_position(self, pos, button='left', clicks=1):
        """点击指定位置"""
        x, y = pos
        pyautogui.click(x=x, y=y, button=button, clicks=clicks)
        self.random_delay()

    def move_to_position(self, pos, duration=0.5):
        """移动到指定位置"""
        x, y = pos
        pyautogui.moveTo(x, y, duration=duration)

    def get_pixel_color(self, x, y):
        """获取指定像素颜色"""
        return pyautogui.pixel(x, y)

    def is_color_similar(self, color1, color2, threshold=30):
        """判断颜色是否相似"""
        r1, g1, b1 = color1
        r2, g2, b2 = color2
        return (abs(r1 - r2) < threshold and
                abs(g1 - g2) < threshold and
                abs(b1 - b2) < threshold)

    def enter_dungeon(self):
        """进入副本"""
        self.log("正在进入文殊洞副本...")

        # 点击进入副本按钮
        self.click_position(self.positions['enter_dungeon'])
        time.sleep(2)

        # 点击开始挑战
        self.click_position(self.positions['start_challenge'])
        time.sleep(3)

        self.current_state = "副本中"

    def combat_routine(self):
        """战斗流程"""
        self.log("开始战斗流程...")

        # 使用增益技能
        self.press_key(self.skill_keys['buff_skill'])
        time.sleep(1)

        # 主要战斗循环
        fight_duration = random.randint(60, 120)  # 战斗时间60-120秒
        start_time = time.time()

        while time.time() - start_time < fight_duration and not self.stop_flag:
            # 使用主要攻击技能
            self.press_key(self.skill_keys['main_skill'])

            # 随机使用范围技能
            if random.random() < 0.3:  # 30%概率使用范围技能
                self.press_key(self.skill_keys['aoe_skill'])

            # 随机移动避免站桩
            if random.random() < 0.2:  # 20%概率移动
                offset_x = random.randint(-50, 50)
                offset_y = random.randint(-50, 50)
                current_pos = self.positions['center_screen']
                new_pos = (current_pos[0] + offset_x, current_pos[1] + offset_y)
                self.move_to_position(new_pos, duration=0.3)

            # 随机使用药水（低血量时）
            if random.random() < 0.1:  # 10%概率使用药水
                self.press_key(self.skill_keys['heal_potion'])

            # 短暂等待
            time.sleep(random.uniform(0.5, 1.5))

            if self.stop_flag:
                break

        self.log("战斗流程结束")

    def collect_rewards(self):
        """收集奖励"""
        self.log("收集奖励...")

        # 点击领取奖励
        self.click_position(self.positions['accept_reward'])
        time.sleep(2)

        # 按ESC关闭可能弹出的窗口
        self.press_key('esc')
        time.sleep(1)

    def exit_dungeon(self):
        """退出副本"""
        self.log("退出副本...")

        # 点击退出副本
        self.click_position(self.positions['exit_dungeon'])
        time.sleep(1)

        # 确认退出
        self.click_position(self.positions['confirm_exit'])
        time.sleep(3)

        self.current_state = "等待重新进入"

    def wait_for_reset(self):
        """等待副本重置"""
        self.log("等待副本重置...")
        reset_time = random.randint(30, 60)  # 等待30-60秒
        time.sleep(reset_time)

    def single_cycle(self):
        """单次副本循环"""
        self.cycle_count += 1
        self.log(f"开始第 {self.cycle_count} 次副本循环")

        try:
            self.enter_dungeon()
            self.combat_routine()
            self.collect_rewards()
            self.exit_dungeon()
            self.wait_for_reset()

            self.log(f"第 {self.cycle_count} 次副本完成")
            return True

        except Exception as e:
            self.log(f"副本循环出错: {e}")
            return False

    def run(self):
        """主运行函数"""
        self.running = True
        self.stop_flag = False

        self.log("=== 文殊洞自动刷副本脚本启动 ===")
        self.log(f"最大循环次数: {self.max_cycles}")
        self.log("按 F2 键停止脚本")

        while (self.cycle_count < self.max_cycles and
               not self.stop_flag and self.running):

            success = self.single_cycle()

            if not success:
                self.log("检测到异常，暂停10秒后重试")
                time.sleep(10)

            # 每完成3次循环，休息一下
            if self.cycle_count % 3 == 0 and not self.stop_flag:
                self.log("完成3次循环，休息30秒")
                time.sleep(30)

        self.running = False
        self.log(f"脚本运行完成，共完成 {self.cycle_count} 次副本")

    def stop(self):
        """停止脚本"""
        self.stop_flag = True
        self.running = False
        self.log("正在停止脚本...")

    def on_press(self, key):
        """键盘监听回调"""
        try:
            if key == keyboard.Key.f2:  # 按F2停止
                self.stop()
                return False
        except:
            pass


def main():
    # 安全措施：设置故障安全
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5  # 每个PyAutoGUI函数后暂停0.5秒

    # 创建机器人实例
    bot = WenshuCaveAutoBot()

    # 设置键盘监听
    listener = keyboard.Listener(on_press=bot.on_press)
    listener.start()

    # 启动前的确认
    print("=" * 50)
    print("蜀门文殊洞自动刷副本脚本")
    print("=" * 50)
    print("请确保：")
    print("1. 游戏窗口已激活")
    print("2. 角色已在文殊洞副本入口")
    print("3. 技能按键已按脚本配置设置")
    print("4. 游戏分辨率设置为1920x1080")
    print("\n5秒后开始运行，请切换到游戏窗口...")
    print("按 F2 键可随时停止脚本")
    print("=" * 50)

    time.sleep(5)

    # 运行脚本
    try:
        bot.run()
    except KeyboardInterrupt:
        bot.stop()
    except Exception as e:
        print(f"脚本运行出错: {e}")
    finally:
        listener.stop()
        print("脚本已停止")


if __name__ == "__main__":
    # 安装依赖：pip install pyautogui pynput pillow
    main()