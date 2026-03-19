# src/data_models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class TrajectoryPoint(BaseModel):
    """궤적의 한 시점 데이터 모델."""
    timestamp: float = Field(..., description="데이터 수집 시간 (UNIX timestamp)")
    joint_positions: List[float] = Field(..., description="관절 각도 [rad]")
    tcp_pose: List[float] = Field(..., description="툴 중심점(TCP)의 위치 및 방향 [x, y, z, rx, ry, rz]")

class PerformanceReport(BaseModel):
    """최적화 전후 성능 비교 리포트 모델."""
    total_time_baseline: float = Field(..., description="최초 프로그램 총 소요 시간 (초)")
    total_time_optimized: float = Field(..., description="최적화 프로그램 총 소요 시간 (초)")
    time_saving_percentage: float = Field(..., description="시간 절감률 (%)")
    total_distance_baseline: float = Field(..., description="최초 프로그램 총 이동 거리 (m)")
    total_distance_optimized: float = Field(..., description="최적화 프로그램 총 이동 거리 (m)")
    distance_saving_percentage: float = Field(..., description="거리 절감률 (%)")
    segment_time_diff: Dict[str, float] = Field(..., description="구간별 시간 차이 (optimized - baseline)")