# src/rl_agent/ppo_agent.py
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import os
from typing import List, Tuple

# --- Policy Network (Actor) and Value Network (Critic) ---
class Actor(nn.Module):
    """PPO Agent의 정책 네트워크 (Actor)."""
    def __init__(self, state_dim: int, action_dim: int, hidden_dim: int = 128):
        super(Actor, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim),
            nn.Tanh() # Output actions in range [-1, 1]
        )
        # We use a standard deviation parameter for exploration in continuous action space PPO
        self.log_std = nn.Parameter(torch.zeros(action_dim))

    def forward(self, x):
        mean = self.network(x)
        return mean

class Critic(nn.Module):
    """PPO Agent의 가치 네트워크 (Critic)."""
    def __init__(self, state_dim: int, hidden_dim: int = 128):
        super(Critic, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1) # Output value estimate V(s)
        )

    def forward(self, x):
        return self.network(x)

# --- PPO Agent Implementation ---
class PPOAgent:
    def __init__(self, state_dim: int, action_dim: int, config: dict):
        self.config = config
        self.actor = Actor(state_dim, action_dim)
        self.critic = Critic(state_dim)
        self.optimizer_actor = optim.Adam(self.actor.parameters(), lr=config['actor_lr'])
        self.optimizer_critic = optim.Adam(self.critic.parameters(), lr=config['critic_lr'])
        self.gamma = config['gamma'] # Discount factor
        self.tau = config['gae_lambda'] # GAE lambda parameter
        self.clip_ratio = config['clip_ratio'] # PPO clipping parameter

    def load_imitation_policy(self, imitation_model_path: str):
        """모방 모델 가중치를 Actor 네트워크 초기값으로 로드."""
        print(f"Loading imitation policy from {imitation_model_path}...")
        imitation_state_dict = torch.load(imitation_model_path)
        # Assuming imitation model's network structure matches Actor's network structure
        self.actor.network.load_state_dict(imitation_state_dict)
        print("Imitation policy successfully loaded as pre-trained policy.")

    def get_action(self, state: np.ndarray) -> np.ndarray:
        """현재 상태에서 행동을 선택 (정책에 따라 확률적으로 샘플링)."""
        state_tensor = torch.tensor(state, dtype=torch.float32).unsqueeze(0)
        mean = self.actor(state_tensor)
        std = torch.exp(self.actor.log_std)
        dist = torch.distributions.Normal(mean, std)
        action = dist.sample()
        return action.squeeze(0).numpy()

    def update(self, trajectory: List[Tuple[np.ndarray, np.ndarray, float, np.ndarray, bool]]):
        """PPO 알고리즘을 사용하여 정책 및 가치 네트워크 업데이트."""
        # 1. Trajectory processing (calculate returns and advantages)
        states, actions, rewards, next_states, dones = zip(*trajectory)
        states = torch.tensor(np.array(states), dtype=torch.float32)
        actions = torch.tensor(np.array(actions), dtype=torch.float32)
        rewards = torch.tensor(np.array(rewards), dtype=torch.float32)
        next_states = torch.tensor(np.array(next_states), dtype=torch.float32)
        dones = torch.tensor(np.array(dones), dtype=torch.float32)

        # Calculate advantages using GAE (Generalized Advantage Estimation)
        # ... (PPO update logic: Calculate old_log_probs, ratios, advantages, update actor/critic) ...
        # (Implementation details omitted for brevity, focusing on the core concept)

        # Example: Simplified update process (PPO-Clip)
        for _ in range(self.config['ppo_epochs']):
            # Calculate value estimates and advantages
            values = self.critic(states).squeeze()
            # ... calculate returns and advantages ...

            # Actor update (policy gradient)
            # ... calculate PPO loss with clipping ...
            # self.optimizer_actor.zero_grad()
            # actor_loss.backward()
            # self.optimizer_actor.step()

            # Critic update (value function fitting)
            # ... calculate MSE loss for value network ...
            # self.optimizer_critic.zero_grad()
            # critic_loss.backward()
            # self.optimizer_critic.step()

        print(f"PPO update completed for {len(trajectory)} transitions.")

# --- Mock Environment for RL Training ---
class MockRLEnvironment:
    """Mock gymnasium environment for UR5e Sim2Real."""
    def __init__(self, config: dict):
        self.config = config
        self.state_dim = config['state_space']['shape'][0]
        self.action_dim = config['action_space']['shape'][0]
        self.current_state = np.zeros(self.state_dim)
        self.step_count = 0

    def reset(self):
        self.current_state = np.random.uniform(self.config['state_space']['low'][:6], self.config['state_space']['high'][:6], size=6) # Reset joint positions
        self.current_state = np.concatenate([self.current_state, np.zeros(6)]) # Reset velocities to zero
        self.step_count = 0
        return self.current_state

    def step(self, action: np.ndarray):
        # Simulate robot movement based on action (joint velocity command)
        # For simplicity, calculate next state based on current state + action * timestep
        joint_positions = self.current_state[:6] + action * 0.1 # Mock timestep = 0.1s
        joint_velocities = action # Action is velocity command

        # Simulate collision detection (mock logic)
        collision = np.random.rand() < 0.01 # 1% chance of collision

        # Simulate goal check (mock logic)
        goal_reached = np.linalg.norm(joint_positions - np.array(self.config['reward_function']['target_position'])) < 0.05

        # Calculate reward based on reward function weights
        reward = self.calculate_reward(joint_positions, collision, goal_reached)

        # Update next state
        next_state = np.concatenate([joint_positions, joint_velocities])
        self.current_state = next_state
        self.step_count += 1
        done = collision or goal_reached or self.step_count > 100 # Done condition

        return next_state, reward, done, {}

    def calculate_reward(self, joint_positions: np.ndarray, collision: bool, goal_reached: bool) -> float:
        """Reward function calculation based on config."""
        reward = 0.0
        if collision:
            reward += self.config['reward_function']['collision_penalty']
        if goal_reached:
            reward += self.config['reward_function']['success_bonus']
        else:
            # Distance penalty (Euclidean distance from target)
            target_pos = np.array(self.config['reward_function']['target_position'])
            distance = np.linalg.norm(joint_positions - target_pos)
            reward += self.config['reward_function']['distance_penalty'] * distance # Simple distance penalty

        return reward

# --- Main RL Training Loop ---
def run_rl_training(config: dict, pre_trained_model_path: str):
    env = MockRLEnvironment(config['environment'])
    agent = PPOAgent(env.state_dim, env.action_dim, config['ppo_params'])

    # Load pre-trained imitation model to accelerate training
    agent.load_imitation_policy(pre_trained_model_path)

    # Training loop (PPO specific logic)
    for episode in range(config['training_epochs']):
        state = env.reset()
        done = False
        trajectory = []
        episode_reward = 0

        while not done:
            action = agent.get_action(state)
            next_state, reward, done, info = env.step(action)
            trajectory.append((state, action, reward, next_state, done))
            state = next_state
            episode_reward += reward

        # Update PPO policy after collecting trajectory data
        agent.update(trajectory)

        if (episode + 1) % 10 == 0:
            print(f"Episode {episode+1}, Reward: {episode_reward:.2f}")

# --- PPO Hyperparameters Configuration ---
ppo_config = {
    "environment": {
        "name": "UR5e_PickAndPlace_Sim",
        "state_space": {"shape": [12], "low": [-6.28]*6 + [-3.14]*6, "high": [6.28]*6 + [3.14]*6},
        "action_space": {"shape": [6], "low": [-1.0]*6, "high": [1.0]*6},
        "reward_function": {
            "target_position": [0.5, 0.2, 0.3],
            "weights": {"distance_penalty": -1.0, "success_bonus": 100.0, "collision_penalty": -50.0, "velocity_penalty": -0.01}
        }
    },
    "ppo_params": {
        "actor_lr": 3e-4,
        "critic_lr": 1e-3,
        "gamma": 0.99,
        "gae_lambda": 0.95,
        "clip_ratio": 0.2,
        "ppo_epochs": 10
    }
}

if __name__ == "__main__":
    # Assuming imitation model from previous task is saved here
    pre_trained_model_path = "models/imitation_policy.pth"
    run_rl_training(ppo_config, pre_trained_model_path)