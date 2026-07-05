import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QStatusBar,
    QGroupBox, QFormLayout, QSpinBox, QTextEdit
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QColor, QPalette


class MainWindow(QMainWindow):
    log_signal = pyqtSignal(str)
    status_signal = pyqtSignal(str)
    stats_signal = pyqtSignal(int, int)
    enable_disconnect_signal = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mouse Share")
        self.setGeometry(100, 100, 500, 450)
        self.init_ui()
        self._connect_signals()

    def _connect_signals(self):
        self.log_signal.connect(self._do_add_log)
        self.status_signal.connect(self._do_update_status)
        self.stats_signal.connect(self._do_update_stats)
        self.enable_disconnect_signal.connect(self._do_enable_disconnect)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        status_group = QGroupBox("连接状态")
        status_layout = QHBoxLayout(status_group)
        self.status_label = QLabel("已断开")
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(20, 20)
        self.update_status_indicator("disconnected")
        self.control_label = QLabel("无控制权")
        self.control_label.setStyleSheet("color: gray; font-weight: bold;")
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.status_indicator)
        status_layout.addStretch()
        status_layout.addWidget(self.control_label)
        layout.addWidget(status_group)

        role_group = QGroupBox("角色选择")
        role_layout = QHBoxLayout(role_group)
        self.role_combo = QComboBox()
        self.role_combo.addItems(["服务器", "客户端"])
        self.role_combo.currentIndexChanged.connect(self.on_role_changed)
        role_layout.addWidget(QLabel("角色:"))
        role_layout.addWidget(self.role_combo)
        role_layout.addStretch()
        layout.addWidget(role_group)

        server_group = QGroupBox("服务器设置")
        server_layout = QFormLayout(server_group)
        self.port_input = QSpinBox()
        self.port_input.setRange(1024, 65535)
        self.port_input.setValue(5000)
        self.start_server_btn = QPushButton("启动服务器")
        server_layout.addRow("端口:", self.port_input)
        server_layout.addRow(self.start_server_btn)
        layout.addWidget(server_group)

        client_group = QGroupBox("客户端设置")
        client_layout = QFormLayout(client_group)
        self.ip_input = QLineEdit("127.0.0.1")
        self.client_port_input = QSpinBox()
        self.client_port_input.setRange(1024, 65535)
        self.client_port_input.setValue(5000)
        self.connect_btn = QPushButton("连接")
        self.disconnect_btn = QPushButton("断开")
        self.disconnect_btn.setEnabled(False)
        client_layout.addRow("服务器IP:", self.ip_input)
        client_layout.addRow("端口:", self.client_port_input)
        client_layout.addRow(self.connect_btn, self.disconnect_btn)
        layout.addWidget(client_group)

        edge_group = QGroupBox("边缘切换设置")
        edge_layout = QFormLayout(edge_group)
        self.edge_distance_input = QSpinBox()
        self.edge_distance_input.setRange(1, 50)
        self.edge_distance_input.setValue(10)
        self.peer_position_combo = QComboBox()
        self.peer_position_combo.addItems(["右侧", "左侧", "上方", "下方"])
        edge_layout.addRow("边缘距离(像素):", self.edge_distance_input)
        edge_layout.addRow("对方屏幕位置:", self.peer_position_combo)
        layout.addWidget(edge_group)

        log_group = QGroupBox("日志")
        log_layout = QVBoxLayout(log_group)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(100)
        log_layout.addWidget(self.log_text)
        layout.addWidget(log_group)

        stats_group = QGroupBox("统计信息")
        stats_layout = QHBoxLayout(stats_group)
        self.mouse_events_label = QLabel("鼠标事件: 0")
        self.keyboard_events_label = QLabel("键盘事件: 0")
        stats_layout.addWidget(self.mouse_events_label)
        stats_layout.addWidget(self.keyboard_events_label)
        stats_layout.addStretch()
        layout.addWidget(stats_group)

        layout.addStretch()

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

    def update_status_indicator(self, status):
        self.status_signal.emit(status)

    def _do_update_status(self, status):
        palette = self.status_indicator.palette()
        if status == "connected":
            palette.setColor(QPalette.Background, QColor(0, 255, 0))
            self.status_label.setText("已连接")
        elif status == "connecting":
            palette.setColor(QPalette.Background, QColor(255, 255, 0))
            self.status_label.setText("连接中...")
        elif status == "error":
            palette.setColor(QPalette.Background, QColor(255, 0, 0))
            self.status_label.setText("连接错误")
        else:
            palette.setColor(QPalette.Background, QColor(128, 128, 128))
            self.status_label.setText("已断开")
        self.status_indicator.setAutoFillBackground(True)
        self.status_indicator.setPalette(palette)

    def update_control_state(self, has_control):
        """更新控制权状态显示（由 control_changed 信号触发，自动在主线程执行）"""
        if has_control:
            self.control_label.setText("有控制权")
            self.control_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.control_label.setText("无控制权")
            self.control_label.setStyleSheet("color: gray; font-weight: bold;")

    def on_role_changed(self, index):
        pass

    def add_log(self, message):
        self.log_signal.emit(message)

    def _do_add_log(self, message):
        self.log_text.append(message)

    def update_stats(self, mouse_count, keyboard_count):
        self.stats_signal.emit(mouse_count, keyboard_count)

    def _do_update_stats(self, mouse_count, keyboard_count):
        self.mouse_events_label.setText(f"鼠标事件: {mouse_count}")
        self.keyboard_events_label.setText(f"键盘事件: {keyboard_count}")

    def enable_disconnect(self, enabled):
        self.enable_disconnect_signal.emit(enabled)

    def _do_enable_disconnect(self, enabled):
        self.disconnect_btn.setEnabled(enabled)