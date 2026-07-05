import pyautogui

class EdgeDetector:
    def __init__(self, edge_distance=10):
        self.edge_distance = edge_distance
        self.screen_width, self.screen_height = pyautogui.size()

    def check_edge(self, x, y):
        if x <= self.edge_distance:
            return "left"
        elif x >= self.screen_width - self.edge_distance:
            return "right"
        elif y <= self.edge_distance:
            return "top"
        elif y >= self.screen_height - self.edge_distance:
            return "bottom"
        return None

    def update_screen_size(self):
        self.screen_width, self.screen_height = pyautogui.size()

    def set_edge_distance(self, distance):
        self.edge_distance = max(1, min(50, distance))