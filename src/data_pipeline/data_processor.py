# src/data_pipeline/data_processor.py
import json
import numpy as np
from typing import List, Tuple, Dict

# Pydantic data model from context
class RobotState:
    def __init__(self, timestamp: float, joint_positions: List[float], joint_velocities: List[float], safety_status: str, is_moving: bool):
        self.timestamp = timestamp
        self.joint_positions = joint_positions
        self.joint_velocities = joint_velocities
        self.safety_status = safety_status
        self.is_moving = is_moving

def load_and_process_trajectory_data(file_path: str) -> List[Tuple[np.ndarray, np.ndarray]]:
    """
    JSON Lines 파일에서 로봇 궤적 데이터를 로드하고 상태-행동 쌍으로 변환합니다.
    State (S_t): current joint positions
    Action (A_t): next joint positions (S_{t+1})
    """
    trajectory_data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                data = json.loads(line)
                # Mock Pydantic model creation (assuming data integrity checked by validator)
                state = RobotState(**data)
                trajectory_data.append(state.joint_positions)
            except json.JSONDecodeError as e:
                print(f"Skipping invalid JSON line: {e}")

    # Create state-action pairs (S_t, S_{t+1})
    processed_pairs = []
    for i in range(len(trajectory_data) - 1):
        state = np.array(trajectory_data[i], dtype=np.float32)
        next_state = np.array(trajectory_data[i+1], dtype=np.float32)
        processed_pairs.append((state, next_state))

    print(f"Loaded {len(trajectory_data)} data points from {file_path}.")
    print(f"Generated {len(processed_pairs)} state-action pairs for training.")
    return processed_pairs

# --- Example Usage ---
if __name__ == "__main__":
    # Mock data file path based on MLOps Engineer's report context
    mock_data_path = "data/mock_ursim_log.jsonl"
    state_action_pairs = load_and_process_trajectory_data(mock_data_path)
    print(f"First state-action pair sample: S_t={state_action_pairs[0][0]}, S_{t+1}={state_action_pairs[0][1]}")