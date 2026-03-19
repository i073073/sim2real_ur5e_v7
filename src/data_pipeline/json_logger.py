# src/data_pipeline/json_logger.py
import os
import time
import json
from typing import List
from src.data_models import RobotState

class JSONDataLogger:
    """로봇 상태 데이터를 JSON Lines 형식으로 파일에 로깅하는 클래스."""

    def __init__(self, log_dir: str, log_frequency_hz: int, max_file_size_mb: int):
        self.log_dir = log_dir
        self.log_frequency = log_frequency_hz
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024
        self.log_file = None
        self.last_log_time = 0.0
        self.buffer: List[RobotState] = []
        self._open_new_log_file()

    def _open_new_log_file(self):
        """새로운 로그 파일 생성 및 초기화."""
        os.makedirs(self.log_dir, exist_ok=True)
        filename = f"robot_state_{time.strftime('%Y%m%d_%H%M%S')}.jsonl"
        filepath = os.path.join(self.log_dir, filename)
        self.log_file = open(filepath, 'w', encoding='utf-8')
        print(f"Started logging to new file: {filepath}")

    def log_state(self, state: RobotState):
        """수신된 상태 데이터를 버퍼에 저장하고, 주기적으로 파일에 기록."""
        self.buffer.append(state)

        current_time = time.time()
        if current_time - self.last_log_time >= 1.0 / self.log_frequency:
            self._flush_buffer()
            self.last_log_time = current_time

    def _flush_buffer(self):
        """버퍼의 데이터를 파일에 기록하고 파일 크기 확인."""
        if self.buffer:
            for state in self.buffer:
                # Pydantic model to JSON string (JSON Lines format)
                self.log_file.write(state.json() + '\n')
            self.buffer.clear()
            self.log_file.flush()

            # Check file size for rotation
            if self.log_file.tell() > self.max_file_size_bytes:
                print(f"Log file size exceeded {self.max_file_size_bytes} bytes. Rotating file.")
                self.stop_logging()
                self._open_new_log_file()

    def stop_logging(self):
        """로깅 종료 및 파일 닫기."""
        if self.log_file:
            self._flush_buffer() # Ensure all remaining data is written
            self.log_file.close()
            print("Logging stopped.")