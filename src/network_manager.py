import socket
import json
import threading


class NetworkManager:
    def __init__(self):
        self.socket = None
        self.connection = None
        self.status = "disconnected"
        self.lock = threading.Lock()
        self._recv_buffer = ""

    def start_server(self, port):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind(("0.0.0.0", port))
            self.socket.listen(1)
            self.socket.settimeout(1.0)
            self.status = "connecting"

            def accept_connection():
                # 循环等待客户端连接，1 秒超时是为了能响应 socket 关闭
                while self.status == "connecting":
                    try:
                        conn, addr = self.socket.accept()
                        with self.lock:
                            self.connection = conn
                            self.connection.settimeout(1.0)
                            self.status = "connected"
                        break
                    except socket.timeout:
                        continue
                    except OSError:
                        break  # socket 已关闭

            threading.Thread(target=accept_connection, daemon=True).start()
            return True
        except Exception:
            return False

    def connect_client(self, host, port):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.connection = self.socket
            self.connection.settimeout(1.0)
            self.status = "connected"
            return True
        except Exception:
            return False

    def send_event(self, event):
        if self.status != "connected" or not self.connection:
            return False
        try:
            data = json.dumps(event) + "\n"
            self.connection.sendall(data.encode("utf-8"))
            return True
        except Exception:
            self.status = "disconnected"
            return False

    def send_control_transfer(self, edge):
        """发送控制权切换消息"""
        return self.send_event({"type": "control_transfer", "edge": edge})

    def receive_event(self):
        if self.status != "connected" or not self.connection:
            return None
        try:
            while "\n" not in self._recv_buffer:
                chunk = self.connection.recv(1024)
                if not chunk:
                    self.status = "disconnected"
                    return None
                self._recv_buffer += chunk.decode("utf-8")

            line, self._recv_buffer = self._recv_buffer.split("\n", 1)
            return json.loads(line)
        except socket.timeout:
            return None
        except Exception:
            self.status = "disconnected"
            return None

    def close(self):
        with self.lock:
            if self.connection:
                try:
                    self.connection.close()
                except Exception:
                    pass
            if self.socket:
                try:
                    self.socket.close()
                except Exception:
                    pass
            self.connection = None
            self.socket = None
            self.status = "disconnected"
            self._recv_buffer = ""
