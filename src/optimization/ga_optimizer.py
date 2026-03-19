# src/optimization/ga_optimizer.py
import numpy as np
import random
from typing import List, Dict, Callable

# --- GA Configuration ---
# Define search space for PPO hyperparameters
HYPERPARAMETER_SEARCH_SPACE = {
    "actor_lr": [1e-5, 1e-3],   # Learning rate range
    "critic_lr": [1e-4, 1e-3],
    "gamma": [0.9, 0.999],      # Discount factor range
    "clip_ratio": [0.1, 0.3]    # PPO clip ratio range
}

# --- Genetic Algorithm Core Logic ---
class GeneticOptimizer:
    def __init__(self, search_space: Dict, population_size: int = 20, generations: int = 5):
        self.search_space = search_space
        self.population_size = population_size
        self.generations = generations
        self.population = []

    def initialize_population(self):
        """하이퍼파라미터 공간에서 초기 인구 생성."""
        for _ in range(self.population_size):
            individual = {}
            for param, bounds in self.search_space.items():
                individual[param] = random.uniform(bounds[0], bounds[1])
            self.population.append(individual)

    def evaluate_fitness(self, individual: Dict, fitness_function: Callable) -> float:
        """적합도 함수 실행 (RL 학습을 수행하고 보상을 반환)."""
        # In a real scenario, this would trigger an RL training run in the simulation environment.
        # For mock implementation, we simulate a fitness score based on hyperparameters.
        # The actual fitness function would be: fitness = run_rl_training_with_params(individual)
        
        # Mock fitness calculation: higher gamma and lower learning rate often lead to better performance.
        mock_fitness = individual['gamma'] * 100 - individual['actor_lr'] * 1000 + random.uniform(-10, 10)
        return mock_fitness

    def selection(self, fitnesses: List[float]) -> List[Dict]:
        """룰렛 휠 선택 (Roulette Wheel Selection)을 사용하여 다음 세대 선택."""
        total_fitness = sum(fitnesses)
        probabilities = [f / total_fitness for f in fitnesses]
        selected_indices = np.random.choice(len(self.population), size=self.population_size, p=probabilities)
        return [self.population[i] for i in selected_indices]

    def crossover(self, parent1: Dict, parent2: Dict) -> Dict:
        """단일 지점 교차 (Single-point crossover)를 사용하여 자손 생성."""
        child = {}
        for param in self.search_space.keys():
            child[param] = random.choice([parent1[param], parent2[param]])
        return child

    def mutate(self, individual: Dict, mutation_rate: float = 0.1) -> Dict:
        """돌연변이 적용 (하이퍼파라미터 값을 무작위로 변경)."""
        for param, bounds in self.search_space.items():
            if random.random() < mutation_rate:
                individual[param] = random.uniform(bounds[0], bounds[1])
        return individual

    def run_optimization(self, fitness_function: Callable):
        """GA 최적화 실행."""
        self.initialize_population()
        best_individual = None
        best_fitness = -np.inf

        for gen in range(self.generations):
            fitnesses = [self.evaluate_fitness(individual, fitness_function) for individual in self.population]
            
            # Update best individual
            current_best_index = np.argmax(fitnesses)
            if fitnesses[current_best_index] > best_fitness:
                best_fitness = fitnesses[current_best_index]
                best_individual = self.population[current_best_index]

            print(f"Generation {gen+1}: Best fitness = {best_fitness:.2f}, Average fitness = {np.mean(fitnesses):.2f}")

            # Create new generation
            selected_parents = self.selection(fitnesses)
            next_generation = []
            for i in range(0, self.population_size, 2):
                parent1 = selected_parents[i]
                parent2 = selected_parents[i+1]
                child1 = self.crossover(parent1, parent2)
                child2 = self.crossover(parent2, parent1)
                next_generation.append(self.mutate(child1))
                next_generation.append(self.mutate(child2))
            self.population = next_generation[:self.population_size] # Ensure population size remains constant

        return best_individual

# --- Main Execution ---
if __name__ == "__main__":
    # Mock fitness function: simulates running RL training and returning final reward.
    def mock_rl_fitness_function(params: Dict) -> float:
        # Simulate a complex RL training process where higher gamma and lower LR are better.
        # This function would actually call run_rl_training(params) in practice.
        time.sleep(1) # Simulate training time
        base_score = params['gamma'] * 100 + (1 - params['clip_ratio']) * 50
        noise = random.uniform(-10, 10)
        return base_score + noise

    ga_optimizer = GeneticOptimizer(HYPERPARAMETER_SEARCH_SPACE, population_size=10, generations=5)
    best_hyperparameters = ga_optimizer.run_optimization(mock_rl_fitness_function)
    print("\nGA Optimization Result:")
    print(f"Best Hyperparameters found: {best_hyperparameters}")