# src/data_pipeline/data_validator.py
from typing import List, Dict
from src.data_models import RobotState

class DataValidator:
    """로봇 상태 데이터의 유효성 및 품질을 검사하는 모듈."""

    def __init__(self, validation_config: Dict):
        self.joint_limits = validation_config['joint_limits']
        self.velocity_threshold = validation_config['velocity_threshold']
        self.joint_names = ["shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", 
                            "wrist_1_joint", "wrist_2_joint", "wrist_3_joint"]

    def validate_robot_state(self, state: RobotState) -> bool:
        """주요 데이터 품질 검사를 수행합니다."""
        # 1. Pydantic Model Validation (Schema check)
        # Pydantic handles basic type and structure validation automatically during model creation.
        # We assume the input 'state' object has already passed Pydantic validation.

        # 2. Domain-specific Validation: Joint Position Limits Check
        if not self._check_joint_limits(state.joint_positions):
            print(f"[Data Quality Warning] Joint position out of physical limits: {state.joint_positions}")
            return False

        # 3. Domain-specific Validation: Joint Velocity Limits Check
        if not self._check_velocity_limits(state.joint_velocities):
            print(f"[Data Quality Warning] Joint velocity exceeds threshold: {state.joint_velocities}")
            return False

        # 4. Data Completeness Check (already handled by Pydantic if fields are required)
        # Ensure all required fields (e.g., joint_positions) are present and have correct length.
        if len(state.joint_positions) != 6:
            print(f"[Data Quality Error] Incomplete joint positions data: {len(state.joint_positions)} elements found.")
            return False

        return True

    def _check_joint_limits(self, positions: List[float]) -> bool:
        """각 관절의 현재 위치가 물리적 한계 내에 있는지 확인."""
        for i, pos in enumerate(positions):
            joint_name = self.joint_names[i]
            lower_limit, upper_limit = self.joint_limits[joint_name]
            if not (lower_limit <= pos <= upper_limit):
                return False
        return True

    def _check_velocity_limits(self, velocities: List[float]) -> bool:
        """각 관절의 현재 속도가 최대 허용 속도 내에 있는지 확인."""
        for vel in velocities:
            if abs(vel) > self.velocity_threshold:
                return False
        return True