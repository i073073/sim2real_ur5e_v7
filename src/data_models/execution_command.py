# src/data_models/execution_command.py
from pydantic import BaseModel, Field
from typing import List, Optional

class ExecutionCommand(BaseModel):
    """로봇 실행 명령 데이터 모델"""
    command_id: str = Field(..., description="명령 고유 ID")
    command_type: str = Field(..., description="명령 유형 (e.g., 'move_joint', 'move_linear', 'gripper_control')")
    target_joint_positions: Optional[List[float]] = Field(None, description="목표 관절 각도 [rad] (move_joint 시 사용)")
    target_tcp_pose: Optional[List[float]] = Field(None, description="목표 TCP 위치 [x, y, z, rx, ry, rz] (move_linear 시 사용)")
    speed: float = Field(0.5, description="이동 속도 비율 (0.0 ~ 1.0)")
    gripper_action: Optional[str] = Field(None, description="그리퍼 동작 (e.g., 'open', 'close')")
    priority: int = Field(1, description="명령 우선순위 (1: 일반, 10: 안전 명령)")