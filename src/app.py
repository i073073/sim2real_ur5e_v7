# src/app.py
import streamlit as st
import numpy as np
import threading
import time
import yaml
from src.rtde_client import RTDEClient, URCommandLibrary
from src.data_models import RobotState
from src.data_logger import DataLogger

# --- Global State Management ---
# Use Streamlit's session state to manage connection status and robot data.
if "rtde_client" not in st.session_state:
    st.session_state.rtde_client = None
if "ur_commands" not in st.session_state:
    st.session_state.ur_commands = None
if "robot_state" not in st.session_state:
    st.session_state.robot_state = RobotState(timestamp=0, joint_positions=[0]*6, joint_velocities=[0]*6, safety_status="DISCONNECTED", is_moving=False)
if "data_logger" not in st.session_state:
    st.session_state.data_logger = None

# --- Configuration Loading ---
def load_config(config_path="config/settings.yaml"):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

# --- RTDE Callback Function ---
def update_robot_state(state: RobotState):
    """RTDEClient에서 수신된 데이터를 Streamlit 세션 상태에 업데이트."""
    st.session_state.robot_state = state
    if st.session_state.data_logger:
        st.session_state.data_logger.log_state(state)

# --- UI Functions ---
def connect_ui():
    """연결/해제 버튼 및 상태 표시 UI."""
    config = load_config()
    ip_address = config['robot']['ip_address']

    st.sidebar.title("RTDE Connection Control")
    st.sidebar.write(f"Target IP: {ip_address}")

    if st.session_state.rtde_client and st.session_state.rtde_client.is_connected:
        st.sidebar.success("Connected to URSim")
        if st.sidebar.button("Disconnect"):
            st.session_state.rtde_client.disconnect()
            st.session_state.rtde_client = None
            st.session_state.ur_commands = None
            if st.session_state.data_logger:
                st.session_state.data_logger.stop_logging()
                st.session_state.data_logger = None
            st.experimental_rerun()
    else:
        st.sidebar.error("Disconnected")
        if st.sidebar.button("Connect"):
            st.session_state.rtde_client = RTDEClient(
                ip_address=ip_address,
                receive_port=config['robot']['rtde_receive_port'],
                control_port=config['robot']['rtde_control_port'],
                state_callback=update_robot_state
            )
            if st.session_state.rtde_client.connect():
                st.session_state.ur_commands = URCommandLibrary(st.session_state.rtde_client)
                st.session_state.data_logger = DataLogger(
                    log_dir=config['logging']['log_directory'],
                    log_frequency_hz=config['logging']['log_frequency_hz']
                )
                st.session_state.data_logger.start_logging()
                st.experimental_rerun()

def command_input_ui():
    """명령어 입력 폼 UI."""
    st.title("UR5e Robot Control Interface")

    if st.session_state.ur_commands:
        st.header("1. Joint Space Control (moveJ)")
        st.write("Enter 6 joint positions (in radians) to move to.")
        joint_inputs = []
        cols = st.columns(6)
        for i in range(6):
            joint_inputs.append(cols[i].number_input(f"Joint {i+1} (rad)", value=st.session_state.robot_state.joint_positions[i], format="%.3f"))

        speed = st.slider("Speed (0.1 - 1.0)", min_value=0.1, max_value=1.0, value=0.5, step=0.1)
        acceleration = st.slider("Acceleration (0.1 - 1.0)", min_value=0.1, max_value=1.0, value=0.5, step=0.1)

        if st.button("Execute moveJ"):
            st.session_state.ur_commands.moveJ(joint_inputs, speed, acceleration)
            st.success(f"Sent moveJ command to {joint_inputs}")

        st.header("2. Joint Speed Control (speedJ)")
        st.write("Enter 6 joint velocities (in rad/s) for continuous motion.")
        velocity_inputs = []
        cols_vel = st.columns(6)
        for i in range(6):
            velocity_inputs.append(cols_vel[i].number_input(f"Joint {i+1} Velocity (rad/s)", value=0.0, format="%.3f"))
        
        time_limit = st.number_input("Duration (seconds)", min_value=0.1, value=1.0, step=0.1)
        if st.button("Execute speedJ"):
            st.session_state.ur_commands.speedJ(velocity_inputs, acceleration, time_limit)
            st.success(f"Sent speedJ command with velocities {velocity_inputs}")

        if st.button("STOP Robot", key="stop_button"):
            st.session_state.ur_commands.stop()
            st.warning("Robot STOP command sent.")

    else:
        st.warning("Please connect to the robot first.")

def state_display_ui():
    """로봇 실시간 상태 표시 UI."""
    st.header("Robot Real-time Status")
    state = st.session_state.robot_state
    st.json(state.dict())

    # Update UI every 100ms to reflect real-time changes
    time.sleep(0.1)
    st.experimental_rerun()

# --- Main Application ---
def main():
    connect_ui()
    command_input_ui()
    state_display_ui()

if __name__ == "__main__":
    main()