# src/model_verification/verification_engine.py
import torch
import numpy as np
import math
import json
import time
from typing import List, Dict, Generator, Tuple

# --- Re-use necessary components from context ---
# Mock RobotController and VisualizationManager from Sim2Real Simulator context
class RobotController:
    def __init__(self, robot_model: Dict, tcp_offset: np.ndarray):
        self.robot_model = robot_model
        self.tcp_offset = tcp_offset
        self.current_joint_positions = np.zeros(6)

    def update_joint_positions(self, target_positions: List[float]) -> np.ndarray:
        self.current_joint_positions = np.array(target_positions)
        return self.current_joint_positions

    def calculate_tcp_pose(self, joint_positions: np.ndarray) -> List[float]:
        # Mock FK calculation (simplified example)
        x = math.cos(joint_positions[0]) * 0.5 + math.cos(joint_positions[1]) * 0.2
        y = math.sin(joint_positions[0]) * 0.5
        z = 0.5 + math.sin(joint_positions[1]) * 0.3 + math.cos(joint_positions[2]) * 0.1
        tcp_x = x + self.tcp_offset[0]
        tcp_y = y + self.tcp_offset[1]
        tcp_z = z + self.tcp_offset[2]
        return [tcp_x, tcp_y, tcp_z]

# --- Model Verification Engine ---
class VerificationEngine:
    """학습된 모방 모델의 궤적 성능을 검증하는 엔진."""

    def __init__(self, config: Dict, model_path: str, data_file_path: str):
        self.config = config
        self.data_file_path = data_file_path
        self.robot_controller = RobotController(self.config['robot'], np.array([self.config['tcp_offset']['x'], self.config['tcp_offset']['y'], self.config['tcp_offset']['z']]))
        self.model = self._load_model(model_path)
        self.ground_truth_trajectory = self._load_ground_truth_data()

    def _load_model(self, model_path: str):
        """학습된 모방 모델 로드."""
        from src.imitation_model_trainer import ImitationPolicy # Import model definition
        model = ImitationPolicy()
        model.load_state_dict(torch.load(model_path))
        model.eval()
        print(f"Loaded imitation model from {model_path}")
        return model

    def _load_ground_truth_data(self) -> List[np.ndarray]:
        """실제 로봇의 관절 궤적 데이터 로드."""
        trajectory_data = []
        with open(self.data_file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    trajectory_data.append(np.array(data['joint_positions'], dtype=np.float32))
                except json.JSONDecodeError:
                    pass
        print(f"Loaded {len(trajectory_data)} ground truth data points.")
        return trajectory_data

    def generate_model_trajectory(self) -> List[np.ndarray]:
        """모방 모델을 사용하여 궤적 생성."""
        print("Generating trajectory using imitation model...")
        generated_trajectory = []
        current_state = self.ground_truth_trajectory[0] # Start from the first state of ground truth data

        for _ in range(len(self.ground_truth_trajectory) - 1):
            with torch.no_grad():
                state_tensor = torch.tensor(current_state).float().unsqueeze(0)
                next_state_prediction = self.model(state_tensor).squeeze(0).numpy()

            # Apply the predicted next state to the simulator (for verification purposes)
            self.robot_controller.update_joint_positions(next_state_prediction)
            generated_trajectory.append(next_state_prediction)
            current_state = next_state_prediction # Update current state for next prediction

        return generated_trajectory

    def calculate_trajectory_error(self, generated_trajectory: List[np.ndarray]) -> Tuple[float, float]:
        """Ground Truth 궤적과 생성된 궤적 간의 오차 계산."""
        ground_truth = np.array(self.ground_truth_trajectory[1:]) # Compare from S_1 onwards
        generated = np.array(generated_trajectory)

        # Ensure lengths match
        min_len = min(len(ground_truth), len(generated))
        ground_truth = ground_truth[:min_len]
        generated = generated[:min_len]

        # Calculate Euclidean distance for each point (position only)
        position_diffs = np.linalg.norm(ground_truth - generated, axis=1)

        mean_error = np.mean(position_diffs)
        max_error = np.max(position_diffs)

        return mean_error, max_error

# --- Main Verification Execution ---
if __name__ == "__main__":
    # Load configuration from YAML file (mocked here)
    sim_config = {
        "simulation": {"name": "UR5e_Sim2Real_Environment"},
        "robot": {"model_path": "data/ur5e.urdf"},
        "tcp_offset": {"x": 0.0, "y": 0.0, "z": 0.050}
    }

    # Mock data file path based on MLOps Engineer's report context
    mock_data_path = "data/mock_ursim_log.jsonl"
    model_path = "models/imitation_policy.pth"

    # Run verification process
    verification_engine = VerificationEngine(sim_config, model_path, mock_data_path)
    generated_trajectory = verification_engine.generate_model_trajectory()
    mean_error, max_error = verification_engine.calculate_trajectory_error(generated_trajectory)

    print("\n--- Model Verification Results ---")
    print(f"Average Trajectory Deviation (Ground Truth vs Model): {mean_error:.6f} radians")
    print(f"Maximum Trajectory Deviation (Ground Truth vs Model): {max_error:.6f} radians")