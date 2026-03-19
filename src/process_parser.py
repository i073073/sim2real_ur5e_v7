# src/process_parser.py
import re
from typing import List, Optional
from src.data_models import WaypointClassification

class ProcessParser:
    """URScript 프로그램 파일을 파싱하여 웨이포인트를 추출하는 모듈."""

    def __init__(self):
        # Regex to capture move commands (movej, movel) and extract pose data.
        # Pattern: command_name(p[...], ...)
        # We assume pose data is in p[x, y, z, rx, ry, rz] format.
        self.move_command_pattern = re.compile(r"(move[j|l])\(p\[(.*?)\](?:,.*)?\)")

    def parse_program(self, program_content: str) -> List[WaypointClassification]:
        """
        URScript 내용을 파싱하여 웨이포인트 목록을 생성합니다.
        :param program_content: 로봇 프로그램 텍스트 내용.
        :return: WaypointClassification 객체 목록.
        """
        waypoints = []
        lines = program_content.splitlines()
        index = 0

        for line in lines:
            match = self.move_command_pattern.search(line)
            if match:
                # Extract original command and pose string
                original_command = line.strip()
                pose_str = match.group(2) # e.g., "0.1, -0.2, 0.3, 0, 3.14, 0"

                # Parse pose string into list of floats
                try:
                    pose = [float(val.strip()) for val in pose_str.split(',')]
                    # Create WaypointClassification object
                    waypoint = WaypointClassification(
                        index=index,
                        original_command=original_command,
                        pose=pose,
                        classification="Optional" # Default classification for new points
                    )
                    waypoints.append(waypoint)
                    index += 1
                except ValueError:
                    print(f"Warning: Failed to parse pose data in line: {line}")

        return waypoints