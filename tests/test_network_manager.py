import pytest
from src.network_manager import NetworkManager

def test_network_manager_initialization():
    nm = NetworkManager()
    assert nm is not None
    assert nm.status == "disconnected"

def test_network_manager_start_server():
    nm = NetworkManager()
    result = nm.start_server(5555)
    assert result is True
    nm.close()

def test_network_manager_send_receive_event():
    import threading
    import time
    
    server = NetworkManager()
    client = NetworkManager()
    
    def run_server():
        server.start_server(5001)
        event = server.receive_event()
        assert event["type"] == "test"
        server.close()
    
    server_thread = threading.Thread(target=run_server)
    server_thread.start()
    time.sleep(0.5)
    
    client.connect_client("localhost", 5001)
    assert client.status == "connected"
    client.send_event({"type": "test", "data": "hello"})
    client.close()
    
    server_thread.join(timeout=5)