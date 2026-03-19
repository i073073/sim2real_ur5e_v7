# src/safety_layer/safety_monitor_agent.py
import yaml
import numpy as np
import time
from typing import List, Dict
from src.data_models import RobotState
from src.rtde_client import URCommandLibrary # Assuming URCommandLibrary is available

class SafetyMonitorAgent:
    """실시간 로봇 상태를 모니터링하고 비상 정지 명령을 내리는 에이전트."""

    def __init__(self, config_path: str = "config/settings.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        self.validation_config = self.config['data_validation']
        self.ur_command_library = None # Will be set during initialization

    def set_command_library(self, ur_command_library: URCommandLibrary):
        """URCommandLibrary 인스턴스 주입."""
        self.ur_command_library = ur_command_library

    def process_robot_state(self, state: RobotState):
        """RTDEClient 콜백: 수신된 상태 데이터에 대한 안전 검사."""
        # 1. Check for external safety status changes
        if state.safety_status == "EMERGENCY_STOP":
            print("[CRITICAL ALERT] Hardware E-stop detected. System halt.")
            # No further action needed, hardware already stopped.
            return

        # 2. Check joint position limits (physical constraints)
        if not self._check_joint_limits(state.joint_positions):
            print(f"[SAFETY VIOLATION] Joint position out of limits: {state.joint_positions}")
            self._trigger_emergency_stop()
            return

        # 3. Check joint velocity limits (dynamic constraints)
        if not self._check_velocity_limits(state.joint_velocities):
            print(f"[SAFETY VIOLATION] Joint velocity exceeds threshold: {state.joint_velocities}")
            self._trigger_emergency_stop()
            return

        # 4. Collision avoidance check (using Vision Agent data)
        # In a real system, this would involve checking collision detection results from Vision Agent.
        # if self.collision_avoidance_agent.is_collision_imminent(state):
        #     print("[SAFETY VIOLATION] Collision imminent. Initiating avoidance maneuver.")
        #     self._trigger_emergency_stop() # Or trigger avoidance maneuver

    def _check_joint_limits(self, positions: List[float]) -> bool:
        """각 관절의 현재 위치가 물리적 한계 내에 있는지 확인."""
        joint_names = ["shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", 
                       "wrist_1_joint", "wrist_2_joint", "wrist_3_joint"]
        for i, pos in enumerate(positions):
            joint_name = joint_names[i]
            lower_limit, upper_limit = self.validation_config['joint_limits'][joint_name]
            if not (lower_limit <= pos <= upper_limit):
                return False
        return True

    def _check_velocity_limits(self, velocities: List[float]) -> bool:
        """각 관절의 현재 속도가 최대 허용 속도 내에 있는지 확인."""
        threshold = self.validation_config['velocity_threshold']
        for vel in velocities:
            if abs(vel) > threshold:
                return False
        return True

    def _trigger_emergency_stop(self):
        """소프트웨어 비상 정지 명령 전송."""
        if self.ur_command_library:
            print("[EMERGENCY STOP] Sending stop command to robot.")
            self.ur_command_library.stop()
        else:
            print("[ERROR] URCommandLibrary not initialized in SafetyMonitorAgent.")

# --- Example usage in main application loop ---
# if __name__ == "__main__":
#     # 1. Initialize components
#     config = load_config()
#     safety_monitor = SafetyMonitorAgent(config_path="config/settings.yaml")
#     rtde_client = RTDEClient(..., state_callback=safety_monitor.process_robot_state)
#     ur_commands = URCommandLibrary(rtde_client)
#     safety_monitor.set_command_library(ur_commands)
#     rtde_client.connect()
#     # ... start planning agents ...