import socket
import json
import threading

class NetworkManager:
    def __init__(self):
        self.socket = None
        self.connection = None
        self.status = "disconnected"
        self.lock = threading.Lock()

    def start_server(self, port):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind(("0.0.0.0", port))
            self.socket.listen(1)
            self.socket.settimeout(1.0)
            self.status = "connecting"
            
            def accept_connection():
                try:
                    conn, addr = self.socket.accept()
                    with self.lock:
                        self.connection = conn
                        self.connection.settimeout(1.0)
                        self.status = "connected"
                except socket.timeout:
                    pass
            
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

    def receive_event(self):
        if self.status != "connected" or not self.connection:
            return None
        try:
            buffer = ""
            while "\n" not in buffer:
                chunk = self.connection.recv(1024)
                if not chunk:
                    self.status = "disconnected"
                    return None
                buffer += chunk.decode("utf-8")
            
            line, buffer = buffer.split("\n", 1)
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
