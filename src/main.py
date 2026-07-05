import sys
import threading
import time
import pyautogui
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QObject, pyqtSignal

from .event_listener import EventListener
from .network_manager import NetworkManager
from .input_simulator import InputSimulator
from .edge_detector import EdgeDetector
from .gui.main_window import MainWindow


class EventRelay(QObject):
    """跨线程事件中继，通过信号把工作线程的事件传到主线程"""
    event_received = pyqtSignal(dict)
    log_requested = pyqtSignal(str)
    status_requested = pyqtSignal(str)
    stats_requested = pyqtSignal(int, int)
    control_changed = pyqtSignal(bool)


class MouseShareApp:
    def __init__(self):
        self.event_listener = EventListener()
        self.network_manager = NetworkManager()
        self.input_simulator = InputSimulator()
        self.edge_detector = EdgeDetector()

        self.is_sharing = False
        self.has_control = False  # 当前是否拥有控制权
        self.mouse_event_count = 0
        self.keyboard_event_count = 0

        self.relay = EventRelay()

    def run(self):
        app = QApplication(sys.argv)
        self.window = MainWindow()

        self.window.start_server_btn.clicked.connect(self.start_server)
        self.window.connect_btn.clicked.connect(self.connect_to_server)
        self.window.disconnect_btn.clicked.connect(self.disconnect)
        self.window.role_combo.currentIndexChanged.connect(self.on_role_changed)
        self.window.edge_distance_input.valueChanged.connect(self.on_edge_distance_changed)
        self.window.peer_position_combo.currentIndexChanged.connect(self.on_peer_position_changed)

        self.relay.event_received.connect(self.handle_received_event)
        self.relay.log_requested.connect(self.window.add_log)
        self.relay.status_requested.connect(self.window.update_status_indicator)
        self.relay.stats_requested.connect(self.window.update_stats)
        self.relay.control_changed.connect(self.window.update_control_state)

        self.window.show()
        sys.exit(app.exec_())

    def on_role_changed(self, index):
        is_server = index == 0
        self.window.start_server_btn.setEnabled(is_server)
        self.window.connect_btn.setEnabled(not is_server)

    def on_edge_distance_changed(self, distance):
        self.edge_detector.set_edge_distance(distance)

    def on_peer_position_changed(self, index):
        positions = ["right", "left", "top", "bottom"]
        if 0 <= index < len(positions):
            self.edge_detector.set_peer_position(positions[index])
            self.relay.log_requested.emit(f"对方屏幕位置设置为: {positions[index]}")

    def start_server(self):
        port = self.window.port_input.value()
        if self.network_manager.start_server(port):
            self.relay.log_requested.emit(f"服务器已启动，监听端口 {port}")
            self.relay.status_requested.emit("connecting")
            self.window.enable_disconnect(True)

            def wait_for_connection():
                while self.network_manager.status == "connecting":
                    time.sleep(0.1)
                if self.network_manager.status == "connected":
                    self.relay.log_requested.emit("客户端已连接")
                    self.relay.status_requested.emit("connected")
                    self.start_receiving()
                    # 服务器默认拥有控制权
                    self.grant_control()

            threading.Thread(target=wait_for_connection, daemon=True).start()
        else:
            self.relay.log_requested.emit("启动服务器失败")
            self.relay.status_requested.emit("error")

    def connect_to_server(self):
        host = self.window.ip_input.text()
        port = self.window.client_port_input.value()
        self.relay.status_requested.emit("connecting")

        def do_connect():
            if self.network_manager.connect_client(host, port):
                self.relay.log_requested.emit(f"已连接到 {host}:{port}")
                self.relay.status_requested.emit("connected")
                self.window.enable_disconnect(True)
                self.start_receiving()
                # 客户端默认没有控制权，等待服务器移交
            else:
                self.relay.log_requested.emit("连接失败")
                self.relay.status_requested.emit("error")

        threading.Thread(target=do_connect, daemon=True).start()

    def disconnect(self):
        self.stop_sharing()
        self.network_manager.close()
        self.has_control = False
        self.relay.status_requested.emit("disconnected")
        self.window.enable_disconnect(False)
        self.relay.control_changed.emit(False)
        self.relay.log_requested.emit("已断开连接")

    def grant_control(self):
        """获得控制权：开始监听本地输入"""
        self.has_control = True
        self.start_sharing()
        self.relay.control_changed.emit(True)
        self.relay.log_requested.emit("获得控制权")

    def release_control(self):
        """释放控制权：停止监听本地输入"""
        self.has_control = False
        self.stop_sharing()
        self.relay.control_changed.emit(False)
        self.relay.log_requested.emit("释放控制权")

    def start_sharing(self):
        if self.is_sharing:
            return
        self.is_sharing = True
        self.event_listener.on_event_callback = self.handle_local_event
        self.event_listener.start()
        self.relay.log_requested.emit("开始监听本地输入")

    def stop_sharing(self):
        if not self.is_sharing:
            return
        self.is_sharing = False
        self.event_listener.stop()
        self.event_listener.on_event_callback = None
        self.relay.log_requested.emit("停止监听本地输入")

    def handle_local_event(self, event):
        if not self.has_control or self.network_manager.status != "connected":
            return

        event_type = event.get("type")

        # 检测边缘切换
        if event_type == "mouse_move":
            self.mouse_event_count += 1
            edge = self.edge_detector.check_edge(event["x"], event["y"])
            if edge:
                # 鼠标到达切换边缘，移交控制权
                self.relay.log_requested.emit(f"鼠标到达{edge}边缘，移交控制权")
                self.network_manager.send_control_transfer(edge)
                self.release_control()
                self.relay.stats_requested.emit(self.mouse_event_count, self.keyboard_event_count)
                return

        elif event_type == "mouse_click":
            self.mouse_event_count += 1
        elif event_type == "mouse_scroll":
            self.mouse_event_count += 1
        elif event_type == "keyboard":
            self.keyboard_event_count += 1

        self.relay.stats_requested.emit(self.mouse_event_count, self.keyboard_event_count)
        self.network_manager.send_event(event)

    def start_receiving(self):
        def receive_loop():
            while self.network_manager.status == "connected":
                event = self.network_manager.receive_event()
                if event:
                    self.relay.event_received.emit(event)

        threading.Thread(target=receive_loop, daemon=True).start()

    def handle_received_event(self, event):
        event_type = event.get("type")

        # 处理控制权切换消息
        if event_type == "control_transfer":
            edge = event.get("edge")
            # 对方从 edge 边缘移出，本方从对应边缘进入
            entry_edge = EdgeDetector.get_opposite_edge(edge)
            entry_x, entry_y = self.edge_detector.get_entry_position(entry_edge)
            pyautogui.moveTo(entry_x, entry_y, duration=0)
            self.relay.log_requested.emit(f"接收控制权，鼠标定位到{entry_edge}边缘")
            self.grant_control()
            return

        # 处理普通输入事件（只有没有控制权时才模拟）
        if self.has_control:
            return  # 本方有控制权时忽略远程输入事件

        if event_type == "mouse_move":
            self.input_simulator.simulate_mouse_move(event["x"], event["y"])
            self.mouse_event_count += 1

        elif event_type == "mouse_click":
            self.input_simulator.simulate_mouse_click(event["button"], event["pressed"])
            self.mouse_event_count += 1

        elif event_type == "mouse_scroll":
            self.input_simulator.simulate_mouse_scroll(event["dx"], event["dy"])
            self.mouse_event_count += 1

        elif event_type == "keyboard":
            self.input_simulator.simulate_keyboard(event["key"], event["pressed"])
            self.keyboard_event_count += 1

        self.relay.stats_requested.emit(self.mouse_event_count, self.keyboard_event_count)


def main():
    app = MouseShareApp()
    app.run()


if __name__ == "__main__":
    main()
