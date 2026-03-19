# src/app_process_editor.py
import streamlit as st
import pandas as pd
import yaml
from typing import List, Dict
from src.data_models import WaypointClassification
from src.process_parser import ProcessParser

# --- Global State Management ---
if "parsed_waypoints" not in st.session_state:
    st.session_state.parsed_waypoints = []

# --- UI Functions ---
def load_and_parse_program(uploaded_file):
    """파일 업로드 및 파싱 처리."""
    if uploaded_file:
        program_content = uploaded_file.getvalue().decode("utf-8")
        parser = ProcessParser()
        st.session_state.parsed_waypoints = parser.parse_program(program_content)
        st.success(f"Successfully parsed {len(st.session_state.parsed_waypoints)} waypoints.")
    else:
        st.warning("Please upload a program file first.")

def display_and_classify_waypoints():
    """웨이포인트 목록 표시 및 분류 UI."""
    st.header("Waypoint Classification for AI Planning")
    st.write("Classify each waypoint to guide the AI pathfinding agent. 'Required' points must be visited, 'Optional' points can be optimized away, and 'Delete' points are ignored.")

    if not st.session_state.parsed_waypoints:
        st.info("No waypoints loaded. Upload a program file and click 'Parse'.")
        return

    # Create a DataFrame for easy display and editing in Streamlit
    data = [wp.dict() for wp in st.session_state.parsed_waypoints]
    df = pd.DataFrame(data)
    df = df.set_index('index')

    # Add classification column for editing
    classifications = ["Required", "Optional", "Delete"]
    df['classification'] = df['classification'].astype("category")
    df['classification'] = df['classification'].cat.set_categories(classifications)

    # Display editable table
    edited_df = st.data_editor(df, num_rows="dynamic")

    # Save classified data for AI agent consumption
    if st.button("Save Classified Waypoints"):
        save_classified_waypoints(edited_df.to_dict('records'))

def save_classified_waypoints(edited_data: List[Dict]):
    """분류된 웨이포인트 데이터를 AI 에이전트가 사용할 수 있도록 저장."""
    # Convert back to Pydantic models for validation and processing
    classified_waypoints = [WaypointClassification(**wp) for wp in edited_data]
    
    # Filter out deleted points and prepare for saving
    final_waypoints = [wp.dict() for wp in classified_waypoints if wp.classification != "Delete"]
    
    # Save as YAML for Planning Agent consumption
    output_path = "data/classified_waypoints.yaml"
    with open(output_path, "w") as f:
        yaml.dump(final_waypoints, f)
    st.success(f"Saved {len(final_waypoints)} classified waypoints to {output_path}")

# --- Main Application ---
def main():
    st.set_page_config(layout="wide")
    st.title("URSim Process Editor & AI Planning Interface")

    # File Upload Sidebar
    st.sidebar.header("Load Program File")
    uploaded_file = st.sidebar.file_uploader("Upload URScript Program (.script)", type=["script", "txt"])
    if st.sidebar.button("Parse Program"):
        load_and_parse_program(uploaded_file)

    # Main Content Area
    display_and_classify_waypoints()

# --- Run Application ---
if __name__ == "__main__":
    main()