# tests/test_rtde_functionality.py
import pytest
import unittest.mock as mock
import time
from typing import List

# Import modules from the context (assuming they are in src/)
# We create mock modules for external libraries like rtde_control and rtde_receive
# to simulate robot behavior without actual hardware connection.

# --- Mocking external libraries ---
# Mock rtde_control and rtde_receive modules for unit testing
# We simulate the behavior of a real UR robot controller.
class MockRTDEControlClient:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.is_connected = False
        self.commands_sent = [] # To log sent commands for verification

    def connect(self):
        self.is_connected = True
        return True

    def disconnect(self):
        self.is_connected = False

    def isConnected(self):
        return self.is_connected

    def moveJ(self, joint_positions: List[float], speed: float, acceleration: float):
        self.commands_sent.append({"type": "moveJ", "positions": joint_positions, "speed": speed, "acceleration": acceleration})
        return True

    def moveL(self, tcp_pose: List[float], speed: float, acceleration: float):
        self.commands_sent.append({"type": "moveL", "pose": tcp_pose, "speed": speed, "acceleration": acceleration})
        return True

    def speedJ(self, velocities: List[float], acceleration: float, time: float):
        self.commands_sent.append({"type": "speedJ", "velocities": velocities, "acceleration": acceleration, "time": time})
        return True

    def stopJ(self, acceleration: float):
        self.commands_sent.append({"type": "stopJ", "acceleration": acceleration})
        return True

class MockRTDEReceiveClient:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.is_connected = False
        self.mock_joint_positions = [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]
        self.mock_joint_velocities = [0.0] * 6
        self.mock_safety_status = 1 # 1: NORMAL
        self.mock_robot_mode = 7 # 7: Running

    def connect(self):
        self.is_connected = True
        return True

    def disconnect(self):
        self.is_connected = False

    def isConnected(self):
        return self.is_connected

    def getActualQ(self):
        return self.mock_joint_positions

    def getActualQd(self):
        return self.mock_joint_velocities

    def getSafetyStatus(self):
        return self.mock_safety_status

    def getRobotMode(self):
        return self.mock_robot_mode

# --- Test Fixtures ---
@pytest.fixture
def mock_rtde_clients():
    """Fixture to mock RTDE clients for testing."""
    with mock.patch('rtde_control.RTDEControlClient', new=MockRTDEControlClient) as mock_control, \
         mock.patch('rtde_receive.RTDEReceiveClient', new=MockRTDEReceiveClient) as mock_receive:
        yield mock_control, mock_receive

@pytest.fixture
def rtde_client(mock_rtde_clients):
    """Fixture to initialize RTDEClient with mock dependencies."""
    # Import RTDEClient here to ensure mocks are in place before import.
    from src.rtde_client import RTDEClient
    # Mock callback function to capture received state data
    callback_data = []
    def mock_callback(state):
        callback_data.append(state)

    client = RTDEClient(ip_address="192.168.56.101", receive_port=30004, control_port=30003, state_callback=mock_callback)
    yield client, callback_data
    # Cleanup: Ensure disconnection after test
    if client.is_connected:
        client.disconnect()

@pytest.fixture
def ur_command_library(rtde_client):
    """Fixture to initialize URCommandLibrary."""
    from src.rtde_client import URCommandLibrary
    client, _ = rtde_client
    return URCommandLibrary(client)

# --- Test Cases ---

def test_rtde_connection(rtde_client):
    """TC1: RTDEClient 연결 기능 검증."""
    client, _ = rtde_client
    assert client.connect() == True
    assert client.is_connected == True

def test_rtde_data_acquisition(rtde_client):
    """TC2: RTDEClient 실시간 데이터 수신 및 Pydantic 모델 변환 검증."""
    client, callback_data = rtde_client
    client.connect()

    # Simulate a few receive loop iterations
    for _ in range(3):
        client._receive_loop() # Directly call the internal receive loop for testing

    # Verify data received via callback
    assert len(callback_data) > 0
    received_state = callback_data[-1]

    # Verify Pydantic model structure and data integrity
    assert received_state.timestamp > 0
    assert len(received_state.joint_positions) == 6
    assert received_state.safety_status == "NORMAL"
    assert received_state.is_moving == True

def test_movej_command_execution(ur_command_library, rtde_client):
    """TC3: moveJ 명령어 실행 및 RTDEControlClient 호출 검증."""
    client, _ = rtde_client
    client.connect()

    target_positions = [1.0, -1.0, 1.0, -1.0, -1.0, 1.0]
    speed = 0.8
    acceleration = 0.6

    ur_command_library.moveJ(target_positions, speed, acceleration)

    # Verify that the mock RTDE control client received the correct command
    mock_control_client = client.rtde_c
    assert len(mock_control_client.commands_sent) == 1
    command_data = mock_control_client.commands_sent[0]
    assert command_data["type"] == "moveJ"
    assert command_data["positions"] == target_positions
    assert command_data["speed"] == speed
    assert command_data["acceleration"] == acceleration

def test_speedj_command_execution(ur_command_library, rtde_client):
    """TC4: speedJ 명령어 실행 및 RTDEControlClient 호출 검증."""
    client, _ = rtde_client
    client.connect()

    target_velocities = [0.1, 0.2, 0.0, 0.0, 0.0, 0.0]
    acceleration = 0.3
    time_limit = 2.0

    ur_command_library.speedJ(target_velocities, acceleration, time_limit)

    # Verify that the mock RTDE control client received the correct command
    mock_control_client = client.rtde_c
    assert len(mock_control_client.commands_sent) == 1
    command_data = mock_control_client.commands_sent[0]
    assert command_data["type"] == "speedJ"
    assert command_data["velocities"] == target_velocities
    assert command_data["acceleration"] == acceleration
    assert command_data["time"] == time_limit

def test_safety_stop_command(ur_command_library, rtde_client):
    """TC5: Safety Stop 명령 실행 검증."""
    client, _ = rtde_client
    client.connect()

    ur_command_library.stop()

    mock_control_client = client.rtde_c
    assert len(mock_control_client.commands_sent) == 1
    command_data = mock_control_client.commands_sent[0]
    assert command_data["type"] == "stopJ"
    assert command_data["acceleration"] == 0.5 # Default acceleration for stopJ

# --- Pydantic Data Model Validation Tests ---
def test_pydantic_robot_state_validation():
    """TC6: RobotState Pydantic 모델 유효성 검증."""
    from src.data_models import RobotState
    valid_data = {
        "timestamp": time.time(),
        "joint_positions": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        "joint_velocities": [0.0] * 6,
        "safety_status": "NORMAL",
        "is_moving": True
    }
    state = RobotState(**valid_data)
    assert state.safety_status == "NORMAL"

    # Test invalid data (e.g., wrong type for joint positions)
    invalid_data = valid_data.copy()
    invalid_data["joint_positions"] = "invalid_string"
    with pytest.raises(Exception): # Pydantic validation error expected
        RobotState(**invalid_data)

def test_pydantic_execution_command_validation():
    """TC7: ExecutionCommand Pydantic 모델 유효성 검증."""
    from src.data_models import ExecutionCommand
    valid_data = {
        "command_type": "moveJ",
        "target_positions": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        "speed": 0.5,
        "acceleration": 0.5
    }
    command = ExecutionCommand(**valid_data)
    assert command.command_type == "moveJ"

    # Test missing required field (target_positions)
    invalid_data = valid_data.copy()
    del invalid_data["target_positions"]
    with pytest.raises(Exception):
        ExecutionCommand(**invalid_data)