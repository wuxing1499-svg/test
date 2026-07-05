import sys
import threading
import time
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QThread, pyqtSignal, QObject

from .event_listener import EventListener
from .network_manager import NetworkManager
from .input_simulator import InputSimulator
from .edge_detector import EdgeDetector
from .gui.main_window import MainWindow

class EventSender(QObject):
    event_received = pyqtSignal(dict)

class MouseShareApp:
    def __init__(self):
        self.event_listener = EventListener()
        self.network_manager = NetworkManager()
        self.input_simulator = InputSimulator()
        self.edge_detector = EdgeDetector()
        
        self.is_sharing = False
        self.mouse_event_count = 0
        self.keyboard_event_count = 0
        
        self.event_sender = EventSender()

    def run(self):
        app = QApplication(sys.argv)
        self.window = MainWindow()
        
        self.window.start_server_btn.clicked.connect(self.start_server)
        self.window.connect_btn.clicked.connect(self.connect_to_server)
        self.window.disconnect_btn.clicked.connect(self.disconnect)
        self.window.role_combo.currentIndexChanged.connect(self.on_role_changed)
        self.window.edge_distance_input.valueChanged.connect(self.on_edge_distance_changed)
        
        self.event_sender.event_received.connect(self.handle_received_event)
        
        self.window.show()
        sys.exit(app.exec_())

    def on_role_changed(self, index):
        is_server = index == 0
        self.window.start_server_btn.setEnabled(is_server)
        self.window.connect_btn.setEnabled(not is_server)

    def on_edge_distance_changed(self, distance):
        self.edge_detector.set_edge_distance(distance)

    def start_server(self):
        port = self.window.port_input.value()
        if self.network_manager.start_server(port):
            self.window.add_log(f"服务器已启动，监听端口 {port}")
            self.window.update_status_indicator("connecting")
            self.window.disconnect_btn.setEnabled(True)
            
            def wait_for_connection():
                while self.network_manager.status == "connecting":
                    time.sleep(0.1)
                if self.network_manager.status == "connected":
                    self.window.add_log("客户端已连接")
                    self.window.update_status_indicator("connected")
                    self.start_sharing()
                    self.start_receiving()
            
            threading.Thread(target=wait_for_connection, daemon=True).start()
        else:
            self.window.add_log("启动服务器失败")
            self.window.update_status_indicator("error")

    def connect_to_server(self):
        host = self.window.ip_input.text()
        port = self.window.client_port_input.value()
        self.window.update_status_indicator("connecting")
        
        def do_connect():
            if self.network_manager.connect_client(host, port):
                self.window.add_log(f"已连接到 {host}:{port}")
                self.window.update_status_indicator("connected")
                self.window.disconnect_btn.setEnabled(True)
                self.start_receiving()
            else:
                self.window.add_log("连接失败")
                self.window.update_status_indicator("error")
        
        threading.Thread(target=do_connect, daemon=True).start()

    def disconnect(self):
        self.stop_sharing()
        self.network_manager.close()
        self.window.update_status_indicator("disconnected")
        self.window.disconnect_btn.setEnabled(False)
        self.window.add_log("已断开连接")

    def start_sharing(self):
        if self.is_sharing:
            return
        self.is_sharing = True
        self.event_listener.on_event_callback = self.handle_local_event
        self.event_listener.start()
        self.window.add_log("开始共享输入")

    def stop_sharing(self):
        if not self.is_sharing:
            return
        self.is_sharing = False
        self.event_listener.stop()
        self.event_listener.on_event_callback = None
        self.window.add_log("停止共享输入")

    def handle_local_event(self, event):
        if not self.is_sharing or self.network_manager.status != "connected":
            return
        
        event_type = event.get("type")
        if event_type == "mouse_move":
            self.mouse_event_count += 1
            edge = self.edge_detector.check_edge(event["x"], event["y"])
            if edge and self.window.edge_switch_enabled.currentText() == "启用":
                self.stop_sharing()
                self.window.add_log(f"鼠标到达{edge}边缘，停止共享")
        
        elif event_type == "mouse_click":
            self.mouse_event_count += 1
        elif event_type == "mouse_scroll":
            self.mouse_event_count += 1
        elif event_type == "keyboard":
            self.keyboard_event_count += 1
        
        self.window.update_stats(self.mouse_event_count, self.keyboard_event_count)
        self.network_manager.send_event(event)

    def start_receiving(self):
        def receive_loop():
            while self.network_manager.status == "connected":
                event = self.network_manager.receive_event()
                if event:
                    self.event_sender.event_received.emit(event)
        
        threading.Thread(target=receive_loop, daemon=True).start()

    def handle_received_event(self, event):
        event_type = event.get("type")
        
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
        
        self.window.update_stats(self.mouse_event_count, self.keyboard_event_count)

def main():
    app = MouseShareApp()
    app.run()

if __name__ == "__main__":
    main()
