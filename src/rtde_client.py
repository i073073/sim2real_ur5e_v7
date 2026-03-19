# src/rtde_client.py
import rtde_control
import rtde_receive
import time
import threading
from typing import List, Optional, Callable
from src.data_models import RobotState, ExecutionCommand

class RTDEClient:
    """URSim/UR5e 로봇과의 RTDE 통신을 관리하는 클라이언트."""

    def __init__(self, ip_address: str, receive_port: int, control_port: int, state_callback: Callable):
        self.ip_address = ip_address
        self.receive_port = receive_port
        self.control_port = control_port
        self.state_callback = state_callback
        self.rtde_r = None
        self.rtde_c = None
        self.is_connected = False
        self.stop_event = threading.Event()
        self.receive_thread = None

    def connect(self) -> bool:
        """RTDE 클라이언트 연결 시도."""
        try:
            print(f"Connecting to RTDE receive client at {self.ip_address}:{self.receive_port}...")
            self.rtde_r = rtde_receive.RTDEReceiveClient(self.ip_address, self.receive_port)
            self.rtde_r.connect()
            print(f"Connecting to RTDE control client at {self.ip_address}:{self.control_port}...")
            self.rtde_c = rtde_control.RTDEControlClient(self.ip_address, self.control_port)
            self.rtde_c.connect()

            if self.rtde_r.isConnected() and self.rtde_c.isConnected():
                self.is_connected = True
                print("RTDE clients connected successfully.")
                self.receive_thread = threading.Thread(target=self._receive_loop)
                self.receive_thread.start()
                return True
            else:
                print("Failed to connect to one or both RTDE clients.")
                return False
        except Exception as e:
            print(f"Connection error: {e}")
            return False

    def disconnect(self):
        """RTDE 클라이언트 연결 해제."""
        self.stop_event.set()
        if self.receive_thread:
            self.receive_thread.join()
        if self.rtde_r:
            self.rtde_r.disconnect()
        if self.rtde_c:
            self.rtde_c.disconnect()
        self.is_connected = False
        print("RTDE clients disconnected.")

    def _receive_loop(self):
        """로봇 상태를 실시간으로 수신하는 스레드."""
        while not self.stop_event.is_set():
            try:
                # RTDE data acquisition (typically runs at 125Hz)
                joint_positions = self.rtde_r.getActualQ()
                joint_velocities = self.rtde_r.getActualQd()
                safety_status = self.rtde_r.getSafetyStatus()
                is_moving = self.rtde_r.getRobotMode() == 7 # 7: Running mode

                # Map safety status code to readable string (example mapping)
                safety_status_str = "NORMAL" if safety_status == 1 else "REDUCED" if safety_status == 2 else "EMERGENCY_STOP"

                # Create RobotState Pydantic model instance
                robot_state = RobotState(
                    timestamp=time.time(),
                    joint_positions=joint_positions,
                    joint_velocities=joint_velocities,
                    safety_status=safety_status_str,
                    is_moving=is_moving
                )

                # Send data to callback function (e.g., UI update or logger)
                self.state_callback(robot_state)

            except Exception as e:
                print(f"Error in RTDE receive loop: {e}")
                time.sleep(0.1)

    def send_command(self, command: ExecutionCommand):
        """로봇에게 제어 명령을 전송."""
        if not self.is_connected:
            print("Error: Not connected to robot.")
            return

        print(f"Sending command: {command.command_type} with data {command.target_positions}")

        if command.command_type == "moveJ":
            self.rtde_c.moveJ(command.target_positions, command.speed, command.acceleration)
        elif command.command_type == "moveL":
            # Note: moveL requires TCP pose [x, y, z, rx, ry, rz] as input, not joint positions.
            # We assume target_positions here contains the TCP pose for simplicity.
            # In a real system, Kinematics Agent would convert TCP pose to joint positions first.
            self.rtde_c.moveL(command.target_positions, command.speed, command.acceleration)
        elif command.command_type == "speedJ":
            self.rtde_c.speedJ(command.target_positions, command.acceleration, command.time or 0.0)
        else:
            print(f"Unknown command type: {command.command_type}")

# --- UR Command Library ---
class URCommandLibrary:
    """고수준 UR5e 명령어 라이브러리 (Execution Layer API)"""

    def __init__(self, rtde_client: RTDEClient):
        self.rtde_client = rtde_client

    def moveJ(self, joint_positions: List[float], speed: float = 0.5, acceleration: float = 0.5):
        """관절 공간 이동 (Joint Space Move)"""
        command = ExecutionCommand(
            command_type="moveJ",
            target_positions=joint_positions,
            speed=speed,
            acceleration=acceleration
        )
        self.rtde_client.send_command(command)

    def moveL(self, tcp_pose: List[float], speed: float = 0.5, acceleration: float = 0.5):
        """선형 공간 이동 (Linear Space Move)"""
        command = ExecutionCommand(
            command_type="moveL",
            target_positions=tcp_pose,
            speed=speed,
            acceleration=acceleration
        )
        self.rtde_client.send_command(command)

    def speedJ(self, joint_velocities: List[float], acceleration: float = 0.5, time: float = 1.0):
        """관절 속도 제어 (Joint Speed Control)"""
        command = ExecutionCommand(
            command_type="speedJ",
            target_positions=joint_velocities,
            speed=0, # Speed parameter not used in speedJ command itself, but part of model
            acceleration=acceleration,
            time=time
        )
        self.rtde_client.send_command(command)

    def stop(self):
        """로봇 정지 명령"""
        self.rtde_client.rtde_c.stopJ(0.5) # Stop with acceleration 0.5