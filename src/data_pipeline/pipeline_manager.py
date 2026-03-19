# src/data_pipeline/pipeline_manager.py
import yaml
import time
from src.rtde_client import RTDEClient
from src.data_models import RobotState
from src.data_pipeline.json_logger import JSONDataLogger
from src.data_pipeline.data_validator import DataValidator

class PipelineManager:
    """URSim 데이터 수집, 검증, 저장 파이프라인 관리자."""

    def __init__(self, config_path: str = "config/settings.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize components
        self.rtde_client = RTDEClient(
            ip_address=self.config['robot']['ip_address'],
            receive_port=self.config['robot']['rtde_receive_port'],
            control_port=self.config['robot']['rtde_control_port'],
            state_callback=self.process_robot_state # Set callback to this manager's method
        )
        self.data_logger = JSONDataLogger(
            log_dir=self.config['logging']['log_directory'],
            log_frequency_hz=self.config['logging']['log_frequency_hz'],
            max_file_size_mb=self.config['logging']['max_file_size_mb']
        )
        self.data_validator = DataValidator(self.config['data_validation'])

        # MLOps Monitoring Metrics (Placeholder for Prometheus/Grafana integration)
        self.valid_data_count = 0
        self.invalid_data_count = 0

    def process_robot_state(self, state: RobotState):
        """RTDEClient 콜백: 데이터 검증 및 로깅."""
        # 1. Data Validation and Quality Control
        if self.data_validator.validate_robot_state(state):
            # 2. Data Storage (JSON Lines)
            self.data_logger.log_state(state)
            self.valid_data_count += 1
        else:
            # 3. Data Quality Monitoring (MLOps Integration)
            print(f"[MLOps Alert] Invalid data detected at {state.timestamp}. Skipping storage.")
            self.invalid_data_count += 1

    def start_pipeline(self):
        """파이프라인 시작."""
        print("Starting data collection pipeline...")
        if self.rtde_client.connect():
            self.data_logger.start_logging()
            # Keep the main thread alive while RTDE receive loop runs in background thread
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("Stopping pipeline...")
                self.stop_pipeline()

    def stop_pipeline(self):
        """파이프라인 종료."""
        self.rtde_client.disconnect()
        self.data_logger.stop_logging()
        print(f"Pipeline finished. Valid samples: {self.valid_data_count}, Invalid samples: {self.invalid_data_count}")

# --- Main Execution ---
if __name__ == "__main__":
    manager = PipelineManager()
    manager.start_pipeline()