# src/sim2real_replay.py
import time
import json
import numpy as np
import math
from typing import List, Dict, Generator
from src.data_models import RobotState

# --- Mock Genesis Simulation Framework Classes (from previous context) ---
class RobotController:
    """Manages robot state and kinematics calculations."""
    def __init__(self, robot_model: Dict, tcp_offset: np.ndarray):
        self.robot_model = robot_model
        self.tcp_offset = tcp_offset
        self.current_joint_positions = np.zeros(6)

    def update_joint_positions(self, target_positions: List[float]) -> np.ndarray:
        """Simulate setting new joint positions."""
        self.current_joint_positions = np.array(target_positions)
        return self.current_joint_positions

    def calculate_tcp_pose(self, joint_positions: np.ndarray) -> List[float]:
        """Calculates forward kinematics and applies TCP offset."""
        # This is a mock FK calculation. In a real simulator, this would be a precise calculation based on URDF.
        # Let's assume a mock FK result for a given joint state to simulate simulator's output.
        x = math.cos(joint_positions[0]) * 0.5 + math.cos(joint_positions[1]) * 0.2
        y = math.sin(joint_positions[0]) * 0.5
        z = 0.5 + math.sin(joint_positions[1]) * 0.3 + math.cos(joint_positions[2]) * 0.1
        tcp_x = x + self.tcp_offset[0]
        tcp_y = y + self.tcp_offset[1]
        tcp_z = z + self.tcp_offset[2]
        return [tcp_x, tcp_y, tcp_z]

class VisualizationManager:
    """Handles rendering of robot state and trajectories."""
    def __init__(self):
        pass
    def render_tcp_point(self, pose: List[float], color: str = 'blue'):
        print(f"Rendering Sim TCP point at: [{pose[0]:.3f}, {pose[1]:.3f}, {pose[2]:.3f}] ({color})")
    def render_point_trail(self, trajectory_history: List[List[float]], color: str = 'blue'):
        pass # Mock implementation

# --- New Replay Engine Module ---

class ReplayEngine:
    """URSim 데이터를 시뮬레이터에서 재생하고 Sim2Real 갭을 분석하는 엔진."""

    def __init__(self, config: Dict, data_file_path: str):
        self.config = config
        self.data_file_path = data_file_path
        self.robot_controller = RobotController(self.config['robot'], np.array([self.config['tcp_offset']['x'], self.config['tcp_offset']['y'], self.config['tcp_offset']['z']]))
        self.visualization_manager = VisualizationManager()
        self.sim_trajectory_history = []
        self.real_trajectory_history = []

    def load_replay_data(self) -> Generator[RobotState, None, None]:
        """JSON Lines 파일에서 데이터를 읽어오는 제너레이터."""
        print(f"Loading replay data from {self.data_file_path}...")
        try:
            with open(self.data_file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        yield RobotState(**data) # Re-use Pydantic model for data integrity
                    except json.JSONDecodeError as e:
                        print(f"Skipping invalid JSON line: {e}")
                    except Exception as e:
                        print(f"Error processing data line: {e}")
        except FileNotFoundError:
            print(f"Error: Data file not found at {self.data_file_path}")

    def start_replay(self):
        """데이터를 재생하고 시뮬레이션 궤적을 기록."""
        print("\n--- Starting Sim2Real Replay ---")
        start_time = time.time()
        for i, real_state in enumerate(self.load_replay_data()):
            # 1. Feed real robot's joint positions into the simulator
            self.robot_controller.update_joint_positions(real_state.joint_positions)

            # 2. Simulator calculates its own TCP pose based on its internal model (FK)
            sim_tcp_pose = self.robot_controller.calculate_tcp_pose(real_state.joint_positions)

            # 3. Store real and simulated trajectories for comparison
            self.sim_trajectory_history.append(sim_tcp_pose)
            self.real_trajectory_history.append(real_state.tcp_pose)

            # 4. Visualization (Mock)
            self.visualization_manager.render_tcp_point(sim_tcp_pose, color='blue')
            # self.visualization_manager.render_tcp_point(real_state.tcp_pose, color='red') # Render real point too

            # Simulate real-time speed based on timestamps (optional)
            if i > 0:
                time_diff = real_state.timestamp - self.real_trajectory_history[-2].timestamp
                time.sleep(time_diff) # Adjust for real-time replay

        print("--- Replay Finished ---")
        self.generate_comparison_report()

    def generate_comparison_report(self):
        """Sim2Real 동작 비교 분석 리포트 생성."""
        print("\n--- Sim2Real Gap Analysis Report ---")
        if not self.sim_trajectory_history or not self.real_trajectory_history:
            print("No data collected for comparison.")
            return

        # Calculate metrics (e.g., Euclidean distance between TCP positions)
        real_poses = np.array(self.real_trajectory_history)
        sim_poses = np.array(self.sim_trajectory_history)

        # Ensure lengths match (for simplicity, assume they match in this example)
        min_len = min(len(real_poses), len(sim_poses))
        real_poses = real_poses[:min_len]
        sim_poses = sim_poses[:min_len]

        # Calculate Euclidean distance for each point (position only: x, y, z)
        position_diffs = np.linalg.norm(real_poses[:, :3] - sim_poses[:, :3], axis=1)
        
        # Calculate summary statistics
        mean_error = np.mean(position_diffs)
        max_error = np.max(position_diffs)
        std_dev_error = np.std(position_diffs)

        print(f"Total data points analyzed: {min_len}")
        print(f"Average TCP position error (Sim vs Real): {mean_error:.4f} meters")
        print(f"Maximum TCP position error (Sim vs Real): {max_error:.4f} meters")
        print(f"Standard deviation of error: {std_dev_error:.4f} meters")

        # MLOps Recommendation based on analysis
        if mean_error > 0.01: # Example threshold: 1 cm error
            print("\n[MLOps Recommendation] Sim2Real Gap Detected!")
            print("The average TCP position error exceeds the acceptable threshold (1cm).")
            print("Action required: Review simulator's URDF model parameters (e.g., link lengths, joint offsets) or physical engine settings (e.g., friction, gravity).")
        else:
            print("\n[MLOps Recommendation] Sim2Real Gap within acceptable limits.")
            print("The simulator accurately models the real robot's kinematics for this trajectory.")

# --- Main Execution ---
if __name__ == "__main__":
    # Load configuration from YAML file (mocked here)
    sim_config = {
        "simulation": {"name": "UR5e_Sim2Real_Environment", "physics_engine": "GenesisPhysics", "timestep": 0.001},
        "robot": {
            "model_path": "data/ur5e.urdf",
            "base_position": [0, 0, 0],
            "joint_names": ["shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", "wrist_1_joint", "wrist_2_joint", "wrist_3_joint"],
            "initial_joint_positions": [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]
        },
        "tcp_offset": {"x": 0.0, "y": 0.0, "z": 0.050} # 50mm offset
    }

    # Replay data from collected log file
    replay_engine = ReplayEngine(sim_config, "data/mock_ursim_log.jsonl")
    replay_engine.start_replay()