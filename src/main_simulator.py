# src/main_simulator.py
import time
import numpy as np
import math
from typing import List, Dict

# --- Mock Genesis Simulation Framework Classes ---
# These classes simulate the core functionalities of the Genesis simulation environment.

class GenesisSimulator:
    """Mock Genesis simulation environment."""
    def __init__(self, config: Dict):
        print(f"Initializing Genesis Simulator with config: {config['simulation']['name']}")
        self.config = config
        self.robot_model = self.load_urdf_model(config['robot']['model_path'])
        self.joint_positions = np.array(config['robot']['initial_joint_positions'])
        self.tcp_offset = np.array([config['tcp_offset']['x'], config['tcp_offset']['y'], config['tcp_offset']['z']])
        self.visualization_manager = VisualizationManager()
        self.robot_controller = RobotController(self.robot_model, self.tcp_offset)
        self.trajectory_history = []

    def load_urdf_model(self, model_path: str) -> Dict:
        """Simulate loading URDF model and parsing joint structure."""
        print(f"Loading URDF model from: {model_path}")
        # In a real simulator, this would parse the XML and build the kinematic chain.
        # Here, we return a mock structure.
        return {
            "joint_names": self.config['robot']['joint_names'],
            "kinematics_model": "UR5e_FK_Model" # Placeholder for forward kinematics model
        }

    def run_simulation_step(self, target_joint_positions: List[float]):
        """Runs one simulation step: update state and visualize."""
        # 1. Update robot state based on input command
        self.joint_positions = self.robot_controller.update_joint_positions(target_joint_positions)

        # 2. Calculate current TCP pose
        current_tcp_pose = self.robot_controller.calculate_tcp_pose(self.joint_positions)

        # 3. Store and visualize trajectory
        self.trajectory_history.append(current_tcp_pose)
        self.visualization_manager.render_tcp_point(current_tcp_pose)
        self.visualization_manager.render_point_trail(self.trajectory_history)

    def start_simulation_loop(self):
        """Main simulation loop with joint value input interface."""
        print("\n--- Genesis Simulator Started ---")
        print("Enter 6 joint values (in radians) separated by space.")
        print("Example: 0 -1.57 1.57 -1.57 -1.57 0")
        print("Type 'exit' to quit.")

        while True:
            try:
                user_input = input("Enter joint positions: ")
                if user_input.lower() == 'exit':
                    break

                target_joints = [float(val) for val in user_input.split()]
                if len(target_joints) != 6:
                    print("Error: Please enter exactly 6 joint values.")
                    continue

                # Run a simulation step with the new target joint positions
                self.run_simulation_step(target_joints)

                # Simulate real-time update frequency
                time.sleep(self.config['simulation']['timestep'] * 100) # Slow down for demonstration

            except ValueError:
                print("Invalid input. Please enter numbers.")
            except Exception as e:
                print(f"An error occurred: {e}")

        print("--- Simulation Ended ---")

# --- Robot Control and Kinematics (Execution Layer) ---

class RobotController:
    """Manages robot state and kinematics calculations."""
    def __init__(self, robot_model: Dict, tcp_offset: np.ndarray):
        self.robot_model = robot_model
        self.tcp_offset = tcp_offset
        self.current_joint_positions = np.zeros(6)

    def update_joint_positions(self, target_positions: List[float]) -> np.ndarray:
        """Simulate setting new joint positions."""
        # In a real implementation, this would involve a control loop (e.g., PID)
        # to smoothly transition from current position to target position.
        # For this example, we directly set the target position.
        self.current_joint_positions = np.array(target_positions)
        print(f"Robot moved to joint positions: {self.current_joint_positions}")
        return self.current_joint_positions

    def calculate_tcp_pose(self, joint_positions: np.ndarray) -> List[float]:
        """Calculates forward kinematics and applies TCP offset."""
        # 1. Forward Kinematics (FK) calculation for wrist_3_link
        # This function simulates the calculation of the pose (position and orientation)
        # of the end-effector (wrist_3_link) based on the current joint angles.
        # In reality, this would use a complex D-H parameter model or KDL library.
        # For demonstration, we use a simplified mock calculation.
        # Let's assume a simple mock FK result for a given joint state.
        # The actual calculation would involve matrix transformations.
        
        # Mock FK calculation (simplified example)
        # Example: If joint_positions[0] changes, x changes. If joint_positions[1] changes, z changes.
        x = math.cos(joint_positions[0]) * 0.5 + math.cos(joint_positions[1]) * 0.2
        y = math.sin(joint_positions[0]) * 0.5
        z = 0.5 + math.sin(joint_positions[1]) * 0.3 + math.cos(joint_positions[2]) * 0.1

        # 2. Apply TCP offset (50mm offset defined in config)
        # The TCP pose is wrist_3_link pose + tcp_offset.
        # For simplicity, we add the offset to the mock position calculation.
        tcp_x = x + self.tcp_offset[0]
        tcp_y = y + self.tcp_offset[1]
        tcp_z = z + self.tcp_offset[2]

        return [tcp_x, tcp_y, tcp_z]

# --- Visualization Manager ---

class VisualizationManager:
    """Handles rendering of robot state and trajectories."""
    def __init__(self):
        # Initialize rendering engine (e.g., OpenGL, Unity, etc.)
        pass

    def render_tcp_point(self, pose: List[float]):
        """Renders a single point representing the current TCP location."""
        print(f"Rendering TCP point at: [{pose[0]:.3f}, {pose[1]:.3f}, {pose[2]:.3f}]")
        # In a real simulator, this would draw a marker at the specified coordinates.

    def render_point_trail(self, trajectory_history: List[List[float]]):
        """Renders a trail of points representing the robot's past trajectory."""
        print(f"Rendering trajectory trail (length: {len(trajectory_history)} points).")
        # In a real simulator, this would draw a line connecting the points in history.
        # For demonstration, we print the first and last point.
        if len(trajectory_history) > 1:
            start_point = trajectory_history[0]
            end_point = trajectory_history[-1]
            print(f"Trail start: [{start_point[0]:.3f}, {start_point[1]:.3f}, {start_point[2]:.3f}]")
            print(f"Trail end:   [{end_point[0]:.3f}, {end_point[1]:.3f}, {end_point[2]:.3f}]")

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

    simulator = GenesisSimulator(sim_config)
    simulator.start_simulation_loop()