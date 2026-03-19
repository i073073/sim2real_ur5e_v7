# src/data_logger.py
import csv
import os
import time
from typing import List, Optional
from src.data_models import RobotState

class DataLogger:
    """로봇 상태 데이터를 파일에 로깅하는 클래스."""

    def __init__(self, log_dir: str, log_frequency_hz: int):
        self.log_dir = log_dir
        self.log_frequency = log_frequency_hz
        self.log_file = None
        self.csv_writer = None
        self.last_log_time = 0.0
        self.buffer: List[RobotState] = []

    def start_logging(self):
        """로깅 파일 생성 및 초기화."""
        os.makedirs(self.log_dir, exist_ok=True)
        filename = f"robot_state_{time.strftime('%Y%m%d_%H%M%S')}.csv"
        self.log_file = open(os.path.join(self.log_dir, filename), 'w', newline='')
        self.csv_writer = csv.writer(self.log_file)
        self.csv_writer.writerow(["timestamp", "joint_positions_1", "joint_positions_2", "joint_positions_3",
                                  "joint_positions_4", "joint_positions_5", "joint_positions_6",
                                  "safety_status", "is_moving"])
        print(f"Started logging to {filename} at {self.log_frequency} Hz.")

    def log_state(self, state: RobotState):
        """수신된 상태 데이터를 버퍼에 저장하고, 주기적으로 파일에 기록."""
        self.buffer.append(state)

        current_time = time.time()
        if current_time - self.last_log_time >= 1.0 / self.log_frequency:
            # Downsample and write data from buffer
            if self.buffer:
                # Get the latest state from buffer
                latest_state = self.buffer[-1]
                self.csv_writer.writerow([
                    latest_state.timestamp,
                    *latest_state.joint_positions,
                    latest_state.safety_status,
                    latest_state.is_moving
                ])
                self.buffer.clear()
                self.last_log_time = current_time

    def stop_logging(self):
        """로깅 종료 및 파일 닫기."""
        if self.log_file:
            self.log_file.close()
            print("Logging stopped.")