# tests/test_safety_override.py
import pytest
import unittest.mock as mock
from typing import List
from src.data_models import RobotState
from src.safety_layer.safety_monitor_agent import SafetyMonitorAgent
from src.rtde_client import URCommandLibrary # Assuming URCommandLibrary is available

# --- Mocking external libraries ---
# Mock rtde_control and rtde_receive modules for unit testing
class MockRTDEControlClient:
    def __init__(self, ip, port):
        self.commands_sent = [] # To log sent commands for verification

    def connect(self): return True
    def disconnect(self): pass
    def isConnected(self): return True
    def moveJ(self, joint_positions: List[float], speed: float, acceleration: float): pass # Mocked Planning command
    def stopJ(self, acceleration: float):
        self.commands_sent.append({"type": "stopJ", "acceleration": acceleration})

class MockRTDEReceiveClient:
    def __init__(self, ip, port): pass
    def connect(self): return True
    def disconnect(self): pass
    def isConnected(self): return True
    def getActualQ(self): return [0.0] * 6
    def getActualQd(self): return [0.0] * 6
    def getSafetyStatus(self): return 1 # 1: NORMAL
    def getRobotMode(self): return 7 # 7: Running

# --- Test Fixtures ---
@pytest.fixture
def mock_rtde_clients():
    """Fixture to mock RTDE clients for testing."""
    with mock.patch('rtde_control.RTDEControlClient', new=MockRTDEControlClient) as mock_control, \
         mock.patch('rtde_receive.RTDEReceiveClient', new=MockRTDEReceiveClient) as mock_receive:
        yield mock_control, mock_receive

@pytest.fixture
def safety_monitor_agent(mock_rtde_clients):
    """Fixture to initialize SafetyMonitorAgent with mock dependencies."""
    # Mock configuration for testing purposes
    mock_config = {
        "data_validation": {
            "joint_limits": {
                "shoulder_pan_joint": [-6.28, 6.28], "shoulder_lift_joint": [-6.28, 6.28],
                "elbow_joint": [-3.14, 3.14], "wrist_1_joint": [-6.28, 6.28],
                "wrist_2_joint": [-6.28, 6.28], "wrist_3_joint": [-6.28, 6.28]
            },
            "velocity_threshold": 3.14 # rad/s
        }
    }
    # Mock RTDEClient and URCommandLibrary
    mock_client = mock.Mock()
    mock_ur_commands = URCommandLibrary(mock_client)
    
    # Initialize agent and inject dependencies
    agent = SafetyMonitorAgent()
    agent.config = mock_config # Inject mock config
    agent.set_command_library(mock_ur_commands)
    yield agent, mock_ur_commands

# --- Test Cases ---

def test_safety_monitor_agent_normal_operation(safety_monitor_agent):
    """TC1: 정상 범위 내의 상태 데이터 검증."""
    agent, mock_ur_commands = safety_monitor_agent
    
    # Create valid state data within limits
    valid_state = RobotState(
        timestamp=time.time(),
        joint_positions=[0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
        joint_velocities=[0.1, 0.1, 0.1, 0.1, 0.1, 0.1],
        safety_status="NORMAL",
        is_moving=True
    )
    
    # Process valid state data
    agent.process_robot_state(valid_state)
    
    # Verify no E-stop command was sent
    mock_ur_commands.stop.assert_not_called()

def test_safety_monitor_agent_joint_limit_violation(safety_monitor_agent):
    """TC2: 관절 위치 한계 초과 시 비상 정지 명령 검증."""
    agent, mock_ur_commands = safety_monitor_agent
    
    # Create invalid state data (elbow joint exceeds limit [ -3.14, 3.14])
    invalid_state = RobotState(
        timestamp=time.time(),
        joint_positions=[0.0, -1.57, 3.5, -1.57, -1.57, 0.0],
        joint_velocities=[0.1, 0.1, 0.1, 0.1, 0.1, 0.1],
        safety_status="NORMAL",
        is_moving=True
    )
    
    # Process invalid state data
    agent.process_robot_state(invalid_state)
    
    # Verify E-stop command was sent
    mock_ur_commands.stop.assert_called_once()

def test_safety_monitor_agent_velocity_limit_violation(safety_monitor_agent):
    """TC3: 관절 속도 한계 초과 시 비상 정지 명령 검증."""
    agent, mock_ur_commands = safety_monitor_agent
    
    # Create invalid state data (velocity exceeds threshold 3.14 rad/s)
    invalid_state = RobotState(
        timestamp=time.time(),
        joint_positions=[0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
        joint_velocities=[4.0, 0.1, 0.1, 0.1, 0.1, 0.1], # Velocity violation
        safety_status="NORMAL",
        is_moving=True
    )
    
    # Process invalid state data
    agent.process_robot_state(invalid_state)
    
    # Verify E-stop command was sent
    mock_ur_commands.stop.assert_called_once()