# src/analysis/performance_analyzer.py
import numpy as np
import time
from typing import List, Dict, Tuple
from src.data_models import TrajectoryPoint, PerformanceReport

class PerformanceAnalyzer:
    """로봇 궤적 성능 분석 모듈."""

    def __init__(self, baseline_trajectory: List[TrajectoryPoint], optimized_trajectory: List[TrajectoryPoint]):
        self.baseline_trajectory = baseline_trajectory
        self.optimized_trajectory = optimized_trajectory

    def calculate_metrics(self) -> PerformanceReport:
        """최초 프로그램과 최적화 프로그램의 성능 메트릭을 계산합니다."""
        # 1. Calculate total time
        total_time_baseline = self._calculate_total_time(self.baseline_trajectory)
        total_time_optimized = self._calculate_total_time(self.optimized_trajectory)

        # 2. Calculate total distance
        total_distance_baseline = self._calculate_total_distance(self.baseline_trajectory)
        total_distance_optimized = self._calculate_total_distance(self.optimized_trajectory)

        # 3. Calculate time saving percentage
        time_saving_percentage = ((total_time_baseline - total_time_optimized) / total_time_baseline) * 100

        # 4. Calculate distance saving percentage
        distance_saving_percentage = ((total_distance_baseline - total_distance_optimized) / total_distance_baseline) * 100

        # 5. Calculate segment-wise time difference (mock implementation)
        # Assuming a simple comparison based on a fixed number of segments.
        # In a real scenario, segments would be defined by key waypoints (e.g., approach, pick, retract).
        segment_time_diff = self._calculate_segment_time_diff(total_time_baseline, total_time_optimized)

        return PerformanceReport(
            total_time_baseline=total_time_baseline,
            total_time_optimized=total_time_optimized,
            time_saving_percentage=time_saving_percentage,
            total_distance_baseline=total_distance_baseline,
            total_distance_optimized=total_distance_optimized,
            distance_saving_percentage=distance_saving_percentage,
            segment_time_diff=segment_time_diff
        )

    def _calculate_total_time(self, trajectory: List[TrajectoryPoint]) -> float:
        """궤적의 총 소요 시간 계산."""
        if not trajectory:
            return 0.0
        return trajectory[-1].timestamp - trajectory[0].timestamp

    def _calculate_total_distance(self, trajectory: List[TrajectoryPoint]) -> float:
        """궤적의 총 이동 거리 (TCP 기준) 계산."""
        total_distance = 0.0
        for i in range(len(trajectory) - 1):
            p1 = np.array(trajectory[i].tcp_pose[:3])
            p2 = np.array(trajectory[i+1].tcp_pose[:3])
            total_distance += np.linalg.norm(p2 - p1)
        return total_distance

    def _calculate_segment_time_diff(self, baseline_time: float, optimized_time: float) -> Dict[str, float]:
        """
        구간별 시간 절감/증가 시뮬레이션 (Mock).
        실제로는 웨이포인트 기반으로 구간을 나누어 계산해야 합니다.
        여기서는 전체 시간 절감률을 기반으로 구간별 변화를 시뮬레이션합니다.
        """
        segments = ["Segment A (Approach)", "Segment B (Pick)", "Segment C (Retract)", "Segment D (Move to Place)", "Segment E (Place)"]
        # Simulate time saving in some segments and time increase in others (e.g., for safety)
        # For demonstration, let's assume a total time saving of 20% (e.g., 10s -> 8s)
        # Segment A: -1s, Segment B: +0.2s, Segment C: -0.5s, Segment D: -0.7s, Segment E: 0s
        # Total difference = -1 + 0.2 - 0.5 - 0.7 = -2.0s (20% saving)
        
        # Mock values for demonstration
        time_diffs = {
            "Segment A (Approach)": -1.0,
            "Segment B (Pick)": 0.2,
            "Segment C (Retract)": -0.5,
            "Segment D (Move to Place)": -0.7,
            "Segment E (Place)": 0.0
        }
        return time_diffs

# --- Mock Data Generation ---
def generate_mock_trajectory_data(num_points: int, duration: float, initial_pose: List[float], path_type: str = "straight") -> List[TrajectoryPoint]:
    """Mock trajectory data 생성."""
    trajectory = []
    start_time = time.time()
    for i in range(num_points):
        timestamp = start_time + (i / num_points) * duration
        # Simulate movement from initial pose to a target pose
        # For simplicity, let's generate a simple path.
        progress = i / num_points
        
        # Define a target pose for a simple movement.
        target_pose = [0.5, 0.5, 0.5, 0, 0, 0]
        
        # Interpolate between initial pose and target pose
        interp_pose = [initial_pose[j] + (target_pose[j] - initial_pose[j]) * progress for j in range(6)]
        
        # Add some noise for realism, especially for optimized path (more aggressive movement)
        if path_type == "optimized":
            interp_pose[0] += math.sin(progress * math.pi * 2) * 0.05 # Add some curve for optimization visualization

        trajectory.append(TrajectoryPoint(timestamp=timestamp, joint_positions=[0]*6, tcp_pose=interp_pose))
    return trajectory

# --- Main Execution (Mock Data Generation and Analysis) ---
if __name__ == "__main__":
    # Mock data generation for baseline and optimized programs
    initial_pose = [0.1, 0.1, 0.1, 0, 0, 0]
    baseline_trajectory = generate_mock_trajectory_data(num_points=100, duration=10.0, initial_pose=initial_pose, path_type="straight")
    optimized_trajectory = generate_mock_trajectory_data(num_points=100, duration=8.0, initial_pose=initial_pose, path_type="optimized")

    # Perform analysis
    analyzer = PerformanceAnalyzer(baseline_trajectory, optimized_trajectory)
    report = analyzer.calculate_metrics()
    print("Performance Analysis Report:")
    print(report.json(indent=2))