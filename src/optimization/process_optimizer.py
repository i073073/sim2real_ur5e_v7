# src/optimization/process_optimizer.py
import numpy as np
import random
from typing import List, Dict, Callable, Tuple
import time

# --- Mock Data Models (from previous context) ---
class WaypointClassification:
    """로봇 공정 프로그램에서 추출된 웨이포인트 데이터 모델."""
    def __init__(self, index: int, original_command: str, pose: List[float], classification: str):
        self.index = index
        self.original_command = original_command
        self.pose = pose
        self.classification = classification

# --- Path Simulation Module (Fitness Function Component) ---
class PathSimulator:
    """
    시뮬레이션 환경을 모방하여 궤적의 소요 시간을 계산하는 모듈.
    실제 구현에서는 Genesis Simulator API를 호출하여 시뮬레이션을 실행합니다.
    """
    def __init__(self, constraints: Dict):
        self.constraints = constraints
        self.collision_map = self._load_collision_map() # Mock collision map

    def _load_collision_map(self) -> List[Tuple[float, float, float]]:
        """Mock: 환경 내 장애물 위치 (TCP 좌표 기준)"""
        return [(0.2, 0.1, 0.2), (0.4, 0.3, 0.3)]

    def calculate_trajectory_time(self, trajectory: List[WaypointClassification]) -> float:
        """주어진 웨이포인트 시퀀스에 대한 총 소요 시간 계산."""
        total_time = 0.0
        current_pose = self._get_initial_pose() # Home position or start position

        for waypoint in trajectory:
            target_pose = waypoint.pose
            move_time, collision = self._simulate_move(current_pose, target_pose)
            
            total_time += move_time
            if collision:
                total_time += self.constraints['collision_penalty'] # Apply penalty
            
            current_pose = target_pose
        
        return total_time

    def _get_initial_pose(self) -> List[float]:
        """시작 위치 (Mock implementation)."""
        return [0.1, -0.2, 0.3, 0, 3.14, 0]

    def _simulate_move(self, start_pose: List[float], end_pose: List[float]) -> Tuple[float, bool]:
        """
        두 웨이포인트 간의 이동 시간 및 충돌 여부 시뮬레이션.
        실제로는 Kinematics Agent의 역기구학/순기구학 계산 및 동역학 모델을 사용합니다.
        """
        # 1. Calculate distance (simplified Euclidean distance for mock)
        distance = np.linalg.norm(np.array(start_pose[:3]) - np.array(end_pose[:3]))

        # 2. Estimate movement time based on constraints (simplified)
        # Time = distance / average_speed (simplified calculation)
        # In reality, this would be based on trapezoidal velocity profile and joint limits.
        max_speed = self.constraints['max_joint_speed']
        move_time = distance / (max_speed * 0.5) # Assume average speed is 50% of max speed

        # 3. Collision check (simplified: check if path intersects with mock obstacles)
        collision = self._check_collision(start_pose, end_pose)

        return move_time, collision

    def _check_collision(self, start_pose: List[float], end_pose: List[float]) -> bool:
        """Mock: 궤적과 장애물 간의 충돌 검사."""
        # For demonstration, check if the midpoint of the path is close to any obstacle.
        midpoint = (np.array(start_pose[:3]) + np.array(end_pose[:3])) / 2
        for obstacle in self.collision_map:
            if np.linalg.norm(midpoint - np.array(obstacle)) < 0.1: # Proximity check (10cm)
                return True
        return False

# --- Genetic Algorithm Implementation ---
class ProcessOptimizer:
    """Genetic Algorithm을 사용하여 웨이포인트 시퀀스를 최적화하는 모듈."""

    def __init__(self, config: Dict, waypoints: List[WaypointClassification]):
        self.config = config
        self.waypoints = waypoints
        self.path_simulator = PathSimulator(config['constraints'])
        self.required_waypoints = [wp for wp in waypoints if wp.classification == "Required"]
        self.optional_waypoints = [wp for wp in waypoints if wp.classification == "Optional"]
        self.population = []

    def initialize_population(self):
        """초기 인구 생성 (선택 웨이포인트 순열)."""
        self.population = []
        for _ in range(self.config['optimization']['population_size']):
            # Create a random permutation of optional waypoints
            individual = random.sample(self.optional_waypoints, len(self.optional_waypoints))
            self.population.append(individual)

    def evaluate_fitness(self, individual: List[WaypointClassification]) -> float:
        """적합도 함수: 1 / (총 소요 시간)."""
        # Construct full trajectory: Required points + individual sequence
        full_trajectory = self._build_full_trajectory(individual)
        total_time = self.path_simulator.calculate_trajectory_time(full_trajectory)
        
        # Fitness = 1 / time (minimize time -> maximize fitness)
        return 1.0 / total_time

    def _build_full_trajectory(self, optional_sequence: List[WaypointClassification]) -> List[WaypointClassification]:
        """필수 웨이포인트와 선택 웨이포인트를 결합하여 전체 궤적 생성."""
        # Simple insertion: insert optional waypoints between required points.
        # For simplicity, we assume a fixed insertion point between required points.
        # A more complex implementation would optimize insertion points too.
        full_trajectory = []
        required_index = 0
        optional_index = 0

        # Assume required points are already sorted by index from parser.
        for wp in self.waypoints:
            if wp.classification == "Required":
                full_trajectory.append(wp)
                # Insert optional points between required points (simplified logic)
                if required_index < len(self.required_waypoints) - 1:
                    # Insert optional points between required point i and i+1
                    # In a real scenario, this logic would be more sophisticated.
                    pass
                required_index += 1
            elif wp.classification == "Optional":
                # For this simple GA, we just reorder optional points.
                pass
        
        # Re-construct based on GA individual (permutation of optional points)
        # Re-implementing based on the GA logic:
        # We need to decide where to insert optional points.
        # Let's assume a simpler model where we just optimize the order of all points.
        # Re-evaluating the problem for simplicity: optimize order of all points except start/end.
        
        # Let's refine the GA model to optimize the order of ALL points (required and optional)
        # but ensure required points maintain their relative order.
        # This requires a more complex crossover/mutation logic.
        
        # Simpler approach: optimize order of optional points only, keeping required points fixed.
        # Let's assume the initial program order is [Req1, Opt1, Req2, Opt2, Req3]
        # GA optimizes [Opt1, Opt2] order.
        # New sequence: [Req1, Opt2, Req2, Opt1, Req3]
        
        # Let's create a new full trajectory based on the optimized optional sequence.
        # This requires a mapping of original indices.
        # For simplicity, let's assume all points are optional for GA, and we check constraints later.
        
        # Let's use a simpler approach for the mock: optimize the order of all points,
        # but penalize heavily if required points are out of order.
        
        # New approach: Optimize the order of optional points only.
        # The full trajectory is built by inserting the optimized optional sequence into the required sequence.
        # Example: Required = [R1, R2, R3], Optional = [O1, O2]
        # GA individual = [O2, O1]
        # Optimized sequence = [R1, O2, R2, O1, R3] (assuming fixed insertion points)
        
        # Let's use the simple insertion logic:
        # Required_points = [R1, R2, R3]
        # Optional_points = [O1, O2] (individual from GA)
        # Full_trajectory = [R1, O1, R2, O2, R3] (simple insertion between required points)
        
        # Let's assume for this mock, we optimize the order of all non-required points.
        # The `individual` represents the order of optional points.
        
        # Re-implementing build_full_trajectory logic based on the sample program:
        # Sample program has: [Start (Req), Approach (Opt), Pick (Req), Retract (Opt), Intermediate (Opt), Place (Req), Home (Req)]
        # Required: [Start, Pick, Place, Home]
        # Optional: [Approach, Retract, Intermediate]
        
        # Let's assume the GA optimizes the order of [Approach, Retract, Intermediate]
        # The full trajectory will be constructed by inserting them.
        # For simplicity, let's just optimize the order of all points in a simplified scenario.
        
        # Let's simplify the GA to optimize a sequence of all points, and check required constraints during fitness evaluation.
        # This is less efficient but easier to implement for demonstration.
        
        # Let's stick to the simpler model: optimize the order of optional points only.
        # The full trajectory is constructed by inserting the optimized optional sequence into the required sequence.
        
        # Let's assume a fixed insertion point between required points for simplicity.
        # For a more robust solution, we would optimize insertion points too.
        
        # Re-implementation for clarity:
        full_trajectory = []
        req_idx = 0
        opt_idx = 0
        for wp in self.waypoints:
            if wp.classification == "Required":
                full_trajectory.append(wp)
            elif wp.classification == "Optional":
                # Insert optional point from individual here based on index mapping
                # This logic is complex. Let's simplify the GA to optimize a sequence of all points.
                pass

        # Simplified GA: optimize order of all points, penalize if required points are out of order.
        # Let's assume `individual` is a permutation of all waypoints.
        # Fitness calculation: check if required points are in correct relative order.
        
        # Let's re-implement GA to optimize the order of optional points only, and insert them into fixed required points.
        # This aligns better with the concept of optimizing "optional" parts of a program.
        
        # Simplified logic:
        # 1. Get required points (fixed) and optional points (to be permuted).
        # 2. GA optimizes permutation of optional points.
        # 3. Fitness function: build full path by inserting optional points between required points.
        
        # Let's assume a simple insertion logic for demonstration:
        # Required points: [R1, R2, R3]
        # Optional points: [O1, O2] (GA individual)
        # Full path: [R1, O1, R2, O2, R3] (simple insertion between required points)
        
        # Re-implementation for clarity:
        full_trajectory = []
        required_waypoints = [wp for wp in self.waypoints if wp.classification == "Required"]
        optional_waypoints = individual # Individual is a permutation of optional waypoints

        # Insert optional points between required points
        for i, req_wp in enumerate(required_waypoints):
            full_trajectory.append(req_wp)
            # Insert optional points between required point i and i+1
            if i < len(optional_waypoints):
                full_trajectory.append(optional_waypoints[i])

        return full_trajectory

    def selection(self, fitnesses: List[float]) -> List[List[WaypointClassification]]:
        """룰렛 휠 선택 (Roulette Wheel Selection)."""
        total_fitness = sum(fitnesses)
        probabilities = [f / total_fitness for f in fitnesses]
        selected_indices = np.random.choice(len(self.population), size=self.config['optimization']['population_size'], p=probabilities)
        return [self.population[i] for i in selected_indices]

    def crossover(self, parent1: List[WaypointClassification], parent2: List[WaypointClassification]) -> List[WaypointClassification]:
        """순서 기반 교차 (Order Crossover)를 사용하여 자손 생성."""
        # This is a standard GA crossover technique for permutations.
        size = len(parent1)
        start, end = sorted(random.sample(range(size), 2))
        child = [None] * size
        child[start:end] = parent1[start:end]
        
        parent2_elements = [item for item in parent2 if item not in child]
        idx = 0
        for i in range(size):
            if child[i] is None:
                child[i] = parent2_elements[idx]
                idx += 1
        return child

    def mutate(self, individual: List[WaypointClassification], mutation_rate: float) -> List[WaypointClassification]:
        """돌연변이 적용 (두 웨이포인트 위치 교환)."""
        if random.random() < mutation_rate:
            idx1, idx2 = random.sample(range(len(individual)), 2)
            individual[idx1], individual[idx2] = individual[idx2], individual[idx1]
        return individual

    def run_optimization(self):
        """GA 최적화 실행."""
        print("Starting GA-based process optimization...")
        self.initialize_population()
        best_individual = None
        best_fitness = -np.inf

        for gen in range(self.config['optimization']['generations']):
            fitnesses = [self.evaluate_fitness(individual) for individual in self.population]
            
            # Update best individual
            current_best_index = np.argmax(fitnesses)
            if fitnesses[current_best_index] > best_fitness:
                best_fitness = fitnesses[current_best_index]
                best_individual = self.population[current_best_index]

            print(f"Generation {gen+1}: Best fitness = {best_fitness:.4f}, Average fitness = {np.mean(fitnesses):.4f}")

            # Create new generation
            selected_parents = self.selection(fitnesses)
            next_generation = []
            for i in range(0, self.config['optimization']['population_size'], 2):
                parent1 = selected_parents[i]
                parent2 = selected_parents[i+1]
                child = self.crossover(parent1, parent2)
                next_generation.append(self.mutate(child, self.config['optimization']['mutation_rate']))
            self.population = next_generation[:self.config['optimization']['population_size']]

        return self._build_full_trajectory(best_individual)

# --- Main Execution ---
if __name__ == "__main__":
    # 1. Load configuration (mock)
    optimization_config = {
        "optimization": {"algorithm": "GA", "population_size": 20, "generations": 50, "mutation_rate": 0.1, "crossover_rate": 0.8},
        "constraints": {"max_joint_speed": 3.14, "max_acceleration": 1.0, "collision_penalty": 1000.0}
    }

    # 2. Define initial waypoints (from Task Decomposition Agent)
    # Based on the sample program in the context:
    # Required: Start, Pick, Place, Home
    # Optional: Approach, Retract, Intermediate
    waypoints_data = [
        WaypointClassification(index=0, original_command="movej(p[0.1, -0.2, 0.3, 0, 3.14, 0], a=1.0, v=0.5)", pose=[0.1, -0.2, 0.3, 0, 3.14, 0], classification="Required"),
        WaypointClassification(index=1, original_command="movel(p[0.15, -0.2, 0.25, 0, 3.14, 0], a=0.8, v=0.3)", pose=[0.15, -0.2, 0.25, 0, 3.14, 0], classification="Optional"),
        WaypointClassification(index=2, original_command="movel(p[0.15, -0.2, 0.1, 0, 3.14, 0], a=0.5, v=0.1)", pose=[0.15, -0.2, 0.1, 0, 3.14, 0], classification="Required"),
        WaypointClassification(index=3, original_command="movel(p[0.15, -0.2, 0.25, 0, 3.14, 0], a=0.8, v=0.3)", pose=[0.15, -0.2, 0.25, 0, 3.14, 0], classification="Optional"),
        WaypointClassification(index=4, original_command="movej(p[0.3, 0.1, 0.4, 0, 3.14, 0], a=1.0, v=0.5)", pose=[0.3, 0.1, 0.4, 0, 3.14, 0], classification="Optional"),
        WaypointClassification(index=5, original_command="movel(p[0.3, 0.1, 0.1, 0, 3.14, 0], a=0.5, v=0.1)", pose=[0.3, 0.1, 0.1, 0, 3.14, 0], classification="Required"),
        WaypointClassification(index=6, original_command="movej(p[0.1, -0.2, 0.3, 0, 3.14, 0], a=1.0, v=0.5)", pose=[0.1, -0.2, 0.3, 0, 3.14, 0], classification="Required")
    ]

    # 3. Optimize process program using GA
    optimizer = ProcessOptimizer(optimization_config, waypoints_data)
    optimized_trajectory = optimizer.run_optimization()

    # 4. Generate optimized program output
    print("\n--- Optimized Process Program ---")
    for wp in optimized_trajectory:
        print(f"Index {wp.index} ({wp.classification}): {wp.original_command}")