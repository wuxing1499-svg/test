import pyautogui


class EdgeDetector:
    """屏幕边缘检测器，支持配置对方屏幕的相对位置"""

    # 对方屏幕相对位置的映射：本方边缘 -> 对方入口边缘
    EDGE_MAP = {
        "right": "left",
        "left": "right",
        "top": "bottom",
        "bottom": "top",
    }

    def __init__(self, edge_distance=10, peer_position="right"):
        self.edge_distance = edge_distance
        self.peer_position = peer_position  # 对方屏幕在本方的哪个方向
        self.screen_width, self.screen_height = pyautogui.size()

    def check_edge(self, x, y):
        """检测鼠标是否到达配置的切换边缘"""
        edge = self._get_edge(x, y)
        if edge and edge == self.peer_position:
            return edge
        return None

    def _get_edge(self, x, y):
        if x <= self.edge_distance:
            return "left"
        elif x >= self.screen_width - self.edge_distance:
            return "right"
        elif y <= self.edge_distance:
            return "top"
        elif y >= self.screen_height - self.edge_distance:
            return "bottom"
        return None

    def get_entry_position(self, from_edge):
        """根据入口边缘计算鼠标出现的起始坐标"""
        if from_edge == "left":
            return (self.edge_distance + 1, self.screen_height // 2)
        elif from_edge == "right":
            return (self.screen_width - self.edge_distance - 1, self.screen_height // 2)
        elif from_edge == "top":
            return (self.screen_width // 2, self.edge_distance + 1)
        elif from_edge == "bottom":
            return (self.screen_width // 2, self.screen_height - self.edge_distance - 1)
        return (self.screen_width // 2, self.screen_height // 2)

    @staticmethod
    def get_opposite_edge(edge):
        """获取对面边缘（鼠标从右边缘出去，从对方左边缘进来）"""
        return EdgeDetector.EDGE_MAP.get(edge, edge)

    def update_screen_size(self):
        self.screen_width, self.screen_height = pyautogui.size()

    def set_edge_distance(self, distance):
        self.edge_distance = max(1, min(50, distance))

    def set_peer_position(self, position):
        if position in ("left", "right", "top", "bottom"):
            self.peer_position = position
