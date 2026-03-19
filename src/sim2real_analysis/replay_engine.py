# src/sim2real_analysis/replay_engine.py
import json
import numpy as np
import math
import matplotlib.pyplot as plt
from typing import List, Dict, Generator, Tuple
from src.data_models import RobotState # Assuming data models are available from context

# --- Mock Genesis Simulation Framework Classes (from previous context) ---
class RobotController:
    """Manages robot state and kinematics calculations."""
    def __init__(self, robot_model: Dict, tcp_offset: np.ndarray):
        self.robot_model = robot_model
        self.tcp_offset = tcp_offset
        self.current_joint_positions = np.zeros(6)
        # Mock forward kinematics model based on URDF parameters from context
        self.urdf_params = {
            "shoulder_pan_joint_origin": [0, 0, 0.163],
            "shoulder_lift_joint_origin": [0, 0.138, 0],
            "elbow_joint_origin": [0, -0.120, 0.425],
            "link_lengths": [0.163, 0.138, 0.425, 0.392, 0.094, 0.0996] # Example link lengths based on URDF
        }

    def update_joint_positions(self, target_positions: List[float]) -> np.ndarray:
        """Simulate setting new joint positions."""
        self.current_joint_positions = np.array(target_positions)
        return self.current_joint_positions

    def calculate_tcp_pose(self, joint_positions: np.ndarray) -> List[float]:
        """Calculates forward kinematics and applies TCP offset."""
        # This function simulates the calculation of the pose (position and orientation)
        # of the end-effector (wrist_3_link) based on the current joint angles.
        # In reality, this would use a complex D-H parameter model or KDL library.
        # For demonstration, we use a simplified mock calculation based on joint values and link lengths.
        
        # Simplified FK calculation (for demonstration purposes only)
        # In a real scenario, this would be a full kinematic chain calculation.
        q1, q2, q3, q4, q5, q6 = joint_positions
        
        # Mock position calculation (simplified)
        # x = f(q1, q2, q3, ...)
        # y = f(q1, q2, q3, ...)
        # z = f(q1, q2, q3, ...)
        # Let's assume a mock FK result for a given joint state to simulate simulator's output.
        # The actual calculation would involve matrix transformations.
        
        # Mock FK calculation (simplified example)
        # Example: If joint_positions[0] changes, x changes. If joint_positions[1] changes, z changes.
        x = math.cos(q1) * (self.urdf_params["link_lengths"][2] + self.urdf_params["link_lengths"][3]) + math.cos(q2) * 0.2
        y = math.sin(q1) * (self.urdf_params["link_lengths"][2] + self.urdf_params["link_lengths"][3])
        z = self.urdf_params["link_lengths"][0] + math.sin(q2) * 0.3 + math.cos(q3) * 0.1

        # Apply TCP offset (50mm offset defined in config)
        tcp_x = x + self.tcp_offset[0]
        tcp_y = y + self.tcp_offset[1]
        tcp_z = z + self.tcp_offset[2]

        return [tcp_x, tcp_y, tcp_z]

class ReplayEngine:
    """URSim 데이터를 시뮬레이터에서 재생하고 Sim2Real 갭을 분석하는 엔진."""

    def __init__(self, config: Dict, data_file_path: str):
        self.config = config
        self.data_file_path = data_file_path
        self.robot_controller = RobotController(self.config['robot'], np.array([self.config['tcp_offset']['x'], self.config['tcp_offset']['y'], self.config['tcp_offset']['z']]))
        self.sim_trajectory_history = []
        self.real_trajectory_history = []
        self.time_history = []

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
        for i, real_state in enumerate(self.load_replay_data()):
            # 1. Feed real robot's joint positions into the simulator
            self.robot_controller.update_joint_positions(real_state.joint_positions)

            # 2. Simulator calculates its own TCP pose based on its internal model (FK)
            sim_tcp_pose = self.robot_controller.calculate_tcp_pose(real_state.joint_positions)

            # 3. Store real and simulated trajectories for comparison
            self.sim_trajectory_history.append(sim_tcp_pose)
            self.real_trajectory_history.append(real_state.tcp_pose)
            self.time_history.append(real_state.timestamp)

        print("--- Replay Finished ---")
        self.perform_analysis()

    def perform_analysis(self):
        """Sim2Real 동작 비교 분석 리포트 생성."""
        print("\n--- Sim2Real Gap Analysis Report ---")
        if not self.sim_trajectory_history or not self.real_trajectory_history:
            print("No data collected for comparison.")
            return

        # Prepare data for analysis
        real_poses = np.array(self.real_trajectory_history)
        sim_poses = np.array(self.sim_trajectory_history)

        # Ensure lengths match (for simplicity, assume they match in this example)
        min_len = min(len(real_poses), len(sim_poses))
        real_poses = real_poses[:min_len]
        sim_poses = sim_poses[:min_len]

        # Calculate metrics (e.g., Euclidean distance between TCP positions)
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

        # Visualization (Mock implementation)
        self.plot_trajectory_comparison(real_poses, sim_poses)

    def plot_trajectory_comparison(self, real_poses: np.ndarray, sim_poses: np.ndarray):
        """실제 궤적과 시뮬레이션 궤적을 3D로 시각화 (Mock)."""
        print("\n[Visualization] Generating 3D trajectory comparison plot...")
        # In a real implementation, this would use matplotlib or a dedicated visualization library.
        # For demonstration, we'll print key points.
        print("Real Trajectory Start: ", real_poses[0, :3])
        print("Real Trajectory End:   ", real_poses[-1, :3])
        print("Sim Trajectory Start:  ", sim_poses[0, :3])
        print("Sim Trajectory End:    ", sim_poses[-1, :3])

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

    # Replay data from collected log file (mock data)
    # The data file contains real robot states (joint positions and TCP pose from URSim).
    # We assume a mock data file exists at this path for testing.
    mock_data_path = "data/mock_ursim_log.jsonl"
    
    # Run replay and analysis process
    replay_engine = ReplayEngine(sim_config, mock_data_path)
    replay_engine.start_replay()