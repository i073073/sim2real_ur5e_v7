# src/app_dashboard.py
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List, Dict
from src.analysis.performance_analyzer import PerformanceAnalyzer, generate_mock_trajectory_data
from src.data_models import TrajectoryPoint, PerformanceReport

# --- Data Generation and Analysis (Mock) ---
def load_data_and_analyze() -> Tuple[PerformanceReport, List[TrajectoryPoint], List[TrajectoryPoint]]:
    """Mock data generation and analysis function."""
    initial_pose = [0.1, 0.1, 0.1, 0, 0, 0]
    baseline_trajectory = generate_mock_trajectory_data(num_points=100, duration=10.0, initial_pose=initial_pose, path_type="straight")
    optimized_trajectory = generate_mock_trajectory_data(num_points=100, duration=8.0, initial_pose=initial_pose, path_type="optimized")
    
    analyzer = PerformanceAnalyzer(baseline_trajectory, optimized_trajectory)
    report = analyzer.calculate_metrics()
    return report, baseline_trajectory, optimized_trajectory

# --- Dashboard Visualization Functions ---

def create_heatmap(report: PerformanceReport):
    """구간별 시간 절감/증가 히트맵 시각화."""
    st.header("Segment-wise Time Difference Heatmap")
    st.write("Visualize time savings (green) or increases (red) for each program segment.")

    # Convert segment data to DataFrame for Plotly heatmap
    segment_data = report.segment_time_diff
    segments = list(segment_data.keys())
    time_diffs = list(segment_data.values())

    # Create a DataFrame for heatmap visualization
    heatmap_df = pd.DataFrame({
        "Segment": segments,
        "Time Difference (s)": time_diffs
    })

    # Create heatmap using plotly express
    fig = px.density_heatmap(
        heatmap_df,
        y=["Time Difference (s)"] * len(segments),
        x=segments,
        z=time_diffs,
        color_continuous_scale="RdYlGn", # Red-Yellow-Green scale
        zmin=min(time_diffs) - 0.1, # Set dynamic range for color scale
        zmax=max(time_diffs) + 0.1,
        labels={"x": "Program Segment", "z": "Time Difference (s)"}
    )
    fig.update_layout(yaxis=dict(showticklabels=False)) # Hide y-axis labels for better heatmap view
    st.plotly_chart(fig, use_container_width=True)

def create_3d_trajectory_comparison(baseline_trajectory: List[TrajectoryPoint], optimized_trajectory: List[TrajectoryPoint]):
    """궤적 오버레이 3D 비교 뷰 시각화."""
    st.header("3D Trajectory Comparison")
    st.write("Compare the baseline (blue) and optimized (red) robot trajectories in 3D space.")

    # Extract TCP coordinates for baseline trajectory
    baseline_x = [p.tcp_pose[0] for p in baseline_trajectory]
    baseline_y = [p.tcp_pose[1] for p in baseline_trajectory]
    baseline_z = [p.tcp_pose[2] for p in baseline_trajectory]

    # Extract TCP coordinates for optimized trajectory
    optimized_x = [p.tcp_pose[0] for p in optimized_trajectory]
    optimized_y = [p.tcp_pose[1] for p in optimized_trajectory]
    optimized_z = [p.tcp_pose[2] for p in optimized_trajectory]

    # Create 3D scatter plot using Plotly Graph Objects
    fig = go.Figure(data=[
        go.Scatter3d(
            x=baseline_x, y=baseline_y, z=baseline_z,
            mode='lines',
            line=dict(color='blue', width=4),
            name='Baseline Trajectory'
        ),
        go.Scatter3d(
            x=optimized_x, y=optimized_y, z=optimized_z,
            mode='lines',
            line=dict(color='red', width=4),
            name='Optimized Trajectory'
        )
    ])

    # Add start and end points for clarity
    fig.add_trace(go.Scatter3d(x=[baseline_x[0]], y=[baseline_y[0]], z=[baseline_z[0]], mode='markers', marker=dict(size=8, color='green'), name='Start Point'))
    fig.add_trace(go.Scatter3d(x=[baseline_x[-1]], y=[baseline_y[-1]], z=[baseline_z[-1]], mode='markers', marker=dict(size=8, color='purple'), name='End Point'))

    # Set layout properties
    fig.update_layout(
        scene=dict(
            xaxis_title='X Axis (m)',
            yaxis_title='Y Axis (m)',
            zaxis_title='Z Axis (m)',
            aspectmode='data' # Ensure aspect ratio is consistent
        ),
        title='Trajectory Comparison (Baseline vs Optimized)'
    )
    st.plotly_chart(fig, use_container_width=True)

def create_metric_report(report: PerformanceReport):
    """상세 메트릭 리포트 시각화."""
    st.header("Detailed Performance Metrics")
    st.write("Quantitative comparison of key performance indicators.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Time Saved", f"{report.total_time_baseline - report.total_time_optimized:.2f} seconds", f"{report.time_saving_percentage:.2f}%")
    with col2:
        st.metric("Total Distance Saved", f"{report.total_distance_baseline - report.total_distance_optimized:.2f} meters", f"{report.distance_saving_percentage:.2f}%")
    with col3:
        st.metric("Optimized Time", f"{report.total_time_optimized:.2f} seconds", f"from {report.total_time_baseline:.2f} seconds")

    st.subheader("Segment Analysis Table")
    segment_df = pd.DataFrame(report.segment_time_diff.items(), columns=["Segment", "Time Difference (s)"])
    st.dataframe(segment_df, use_container_width=True)

# --- Main Application ---
def main():
    st.set_page_config(layout="wide")
    st.title("AI Robot Program Optimization Dashboard")

    # Load data and analyze performance
    report, baseline_trajectory, optimized_trajectory = load_data_and_analyze()

    # Display dashboard components
    create_metric_report(report)
    create_heatmap(report)
    create_3d_trajectory_comparison(baseline_trajectory, optimized_trajectory)

# --- Run Application ---
if __name__ == "__main__":
    main()