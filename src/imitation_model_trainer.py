# src/imitation_model_trainer.py
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
import numpy as np
import os
import time
from typing import List, Tuple

# --- Data Loading and Preprocessing (using previously defined logic) ---
# Assuming load_and_process_trajectory_data function is available.
# For demonstration, we'll create mock data here.
def generate_mock_data(num_samples: int = 1000) -> List[Tuple[np.ndarray, np.ndarray]]:
    """Generates mock state-action pairs for training."""
    data = []
    for _ in range(num_samples):
        # Generate a random state (joint positions)
        state = np.random.uniform(-3.14, 3.14, size=6).astype(np.float32)
        # Generate a "next state" by adding small noise, simulating continuous motion.
        next_state = state + np.random.uniform(-0.01, 0.01, size=6).astype(np.float32)
        data.append((state, next_state))
    return data

# --- Custom Dataset Class ---
class RobotTrajectoryDataset(Dataset):
    def __init__(self, data: List[Tuple[np.ndarray, np.ndarray]]):
        self.states = torch.tensor([item[0] for item in data])
        self.next_states = torch.tensor([item[1] for item in data])

    def __len__(self):
        return len(self.states)

    def __getitem__(self, idx):
        return self.states[idx], self.next_states[idx]

# --- Model Definition: Imitation Policy Network ---
class ImitationPolicy(nn.Module):
    """Simple MLP network for Behavioral Cloning."""
    def __init__(self, input_size: int = 6, output_size: int = 6, hidden_size: int = 128):
        super(ImitationPolicy, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, output_size)
        )

    def forward(self, x):
        return self.network(x)

# --- Training Function ---
def train_imitation_model(data_path: str, epochs: int = 100, batch_size: int = 64, learning_rate: float = 1e-3):
    # 1. Load and prepare data
    # In a real scenario, use load_and_process_trajectory_data(data_path)
    # For mock data generation:
    # state_action_pairs = load_and_process_trajectory_data(data_path)
    state_action_pairs = generate_mock_data(num_samples=10000)
    dataset = RobotTrajectoryDataset(state_action_pairs)

    # Split dataset into training and validation sets
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    # 2. Initialize model, optimizer, and loss function
    model = ImitationPolicy()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    criterion = nn.MSELoss()

    # 3. Training loop
    print("Starting imitation model training...")
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for states, next_states in train_loader:
            optimizer.zero_grad()
            predictions = model(states)
            loss = criterion(predictions, next_states)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # Validation phase
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for states, next_states in val_loader:
                predictions = model(states)
                loss = criterion(predictions, next_states)
                val_loss += loss.item()

        if (epoch + 1) % 10 == 0:
            print(f"Epoch [{epoch+1}/{epochs}], Training Loss: {total_loss/len(train_loader):.6f}, Validation Loss: {val_loss/len(val_loader):.6f}")

    # 4. Save model
    model_save_path = "models/imitation_policy.pth"
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    torch.save(model.state_dict(), model_save_path)
    print(f"Trained model saved to {model_save_path}")
    return model

# --- Main Execution ---
if __name__ == "__main__":
    # Mock data file path based on MLOps Engineer's report context
    mock_data_path = "data/mock_ursim_log.jsonl"
    trained_model = train_imitation_model(mock_data_path)