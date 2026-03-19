# src/data_models/robot_state.py
from pydantic import BaseModel, Field
from typing import List

class RobotState(BaseModel):
    """로봇의 실시간 상태 데이터 모델"""
    timestamp: float = Field(..., description="데이터 수집 시간 (UNIX timestamp)")
    joint_positions: List[float] = Field(..., description="현재 관절 각도 [rad]")
    joint_velocities: List[float] = Field(..., description="현재 관절 속도 [rad/s]")
    tcp_pose: List[float] = Field(..., description="툴 중심점(TCP)의 위치 및 방향 [x, y, z, rx, ry, rz]")
    safety_status: str = Field(..., description="로봇 안전 모드 (e.g., 'NORMAL', 'REDUCED', 'EMERGENCY_STOP')")
    is_moving: bool = Field(..., description="로봇이 현재 움직이는 중인지 여부")