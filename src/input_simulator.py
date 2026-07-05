import pyautogui
from pynput.keyboard import Key, Controller

class InputSimulator:
    def __init__(self):
        self.keyboard = Controller()
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0

    def simulate_mouse_move(self, x, y):
        pyautogui.moveTo(x, y, duration=0)

    def simulate_mouse_click(self, button, pressed):
        if pressed:
            if button == "left":
                pyautogui.mouseDown(button="left")
            elif button == "right":
                pyautogui.mouseDown(button="right")
            elif button == "middle":
                pyautogui.mouseDown(button="middle")
        else:
            if button == "left":
                pyautogui.mouseUp(button="left")
            elif button == "right":
                pyautogui.mouseUp(button="right")
            elif button == "middle":
                pyautogui.mouseUp(button="middle")

    def simulate_mouse_scroll(self, dx, dy):
        pyautogui.scroll(int(dy))
        if dx != 0:
            pyautogui.hscroll(int(dx))

    def simulate_keyboard(self, key, pressed):
        try:
            key_obj = getattr(Key, key, None)
            if key_obj:
                if pressed:
                    self.keyboard.press(key_obj)
                else:
                    self.keyboard.release(key_obj)
            else:
                if pressed:
                    self.keyboard.press(key)
                else:
                    self.keyboard.release(key)
        except Exception:
            pass
