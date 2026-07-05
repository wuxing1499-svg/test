import pytest
from src.input_simulator import InputSimulator

def test_input_simulator_initialization():
    simulator = InputSimulator()
    assert simulator is not None

def test_input_simulator_simulate_mouse_move():
    simulator = InputSimulator()
    simulator.simulate_mouse_move(100, 200)

def test_input_simulator_simulate_mouse_click():
    simulator = InputSimulator()
    simulator.simulate_mouse_click("left", True)
    simulator.simulate_mouse_click("left", False)

def test_input_simulator_simulate_keyboard():
    simulator = InputSimulator()
    simulator.simulate_keyboard("a", True)
    simulator.simulate_keyboard("a", False)