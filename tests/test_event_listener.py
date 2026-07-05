import pytest
from src.event_listener import EventListener

def test_event_listener_initialization():
    listener = EventListener()
    assert listener is not None
    assert not listener.is_listening

def test_event_listener_start_stop():
    listener = EventListener()
    listener.start()
    assert listener.is_listening
    listener.stop()
    assert not listener.is_listening