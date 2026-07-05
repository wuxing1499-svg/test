from pynput import keyboard, mouse
import threading

class EventListener:
    def __init__(self):
        self.is_listening = False
        self.keyboard_listener = None
        self.mouse_listener = None
        self.on_event_callback = None

    def start(self):
        if self.is_listening:
            return
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.mouse_listener = mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        self.keyboard_listener.start()
        self.mouse_listener.start()
        self.is_listening = True

    def stop(self):
        if not self.is_listening:
            return
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.is_listening = False

    def _on_key_press(self, key):
        if self.on_event_callback:
            event = {"type": "keyboard", "key": self._key_to_string(key), "pressed": True}
            self.on_event_callback(event)
        return True

    def _on_key_release(self, key):
        if self.on_event_callback:
            event = {"type": "keyboard", "key": self._key_to_string(key), "pressed": False}
            self.on_event_callback(event)
        return True

    def _on_mouse_move(self, x, y):
        if self.on_event_callback:
            event = {"type": "mouse_move", "x": x, "y": y}
            self.on_event_callback(event)
        return True

    def _on_mouse_click(self, x, y, button, pressed):
        if self.on_event_callback:
            event = {"type": "mouse_click", "x": x, "y": y, 
                     "button": str(button).replace("Button.", ""), "pressed": pressed}
            self.on_event_callback(event)
        return True

    def _on_mouse_scroll(self, x, y, dx, dy):
        if self.on_event_callback:
            event = {"type": "mouse_scroll", "x": x, "y": y, "dx": dx, "dy": dy}
            self.on_event_callback(event)
        return True

    def _key_to_string(self, key):
        try:
            return key.char
        except AttributeError:
            return str(key).replace("Key.", "")