# calibrate.py - 用于获取游戏坐标
import pyautogui
import time

def get_mouse_position():
    print("移动鼠标到目标位置，按Ctrl+C获取坐标")
    try:
        while True:
            x, y = pyautogui.position()
            print(f"坐标: ({x}, {y})", end='\r')
            time.sleep(0.1)
    except KeyboardInterrupt:
        x, y = pyautogui.position()
        print(f"\n最终坐标: ({x}, {y})")
        return x, y

if __name__ == "__main__":
    get_mouse_position()