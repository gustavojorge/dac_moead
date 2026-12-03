import argparse
import sys
from collections import deque

import numpy as np
import torch
from torch import nn

ACTIONS = 6
STATE_SIZE = 5
GAMMA = 0.9
REWARD_SCALE = 100.0
LEARNING_RATE = 1e-3
HIDDEN = 64
BATCH_SIZE = 32
BUFFER_SIZE = 10000
TARGET_UPDATE = 10
EPSILON_START = 0.1
WARMUP_FRACTION = 0.3
ALPHA_FLOOR = 0.1
STAGNATION_THRESHOLD = 20


class QNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(STATE_SIZE, HIDDEN), nn.ReLU(),
            nn.Linear(HIDDEN, HIDDEN), nn.ReLU(),
            nn.Linear(HIDDEN, ACTIONS),
        )

    def forward(self, x):
        return self.layers(x)


class DoubleDQN:
    def __init__(self):
        self.online = QNetwork()
        self.target = QNetwork()
        self.target.load_state_dict(self.online.state_dict())
        self.optimizer = torch.optim.Adam(self.online.parameters(), lr=LEARNING_RATE)
        self.buffer = deque(maxlen=BUFFER_SIZE)
        self.updates = 0

    def store(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))

    def ready(self):
        return len(self.buffer) >= BATCH_SIZE

    def train(self, rng):
        if not self.ready():
            return
        batch = [self.buffer[i] for i in rng.choice(len(self.buffer), BATCH_SIZE, replace=False)]
        states = torch.tensor(np.array([b[0] for b in batch]), dtype=torch.float32)
        actions = torch.tensor([b[1] for b in batch], dtype=torch.int64)
        rewards = torch.tensor([b[2] for b in batch], dtype=torch.float32)
        next_states = torch.tensor(np.array([b[3] for b in batch]), dtype=torch.float32)
        done = torch.tensor([b[4] for b in batch], dtype=torch.float32)
        with torch.no_grad():
            next_actions = self.online(next_states).argmax(1, keepdim=True)
            next_values = self.target(next_states).gather(1, next_actions).squeeze(1)
            targets = rewards + GAMMA * next_values * (1.0 - done)
        values = self.online(states).gather(1, actions.unsqueeze(1)).squeeze(1)
        loss = nn.functional.mse_loss(values, targets)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        self.updates += 1
        if self.updates % TARGET_UPDATE == 0:
            self.target.load_state_dict(self.online.state_dict())

    def best_action(self, state):
        with torch.no_grad():
            return int(self.online(torch.tensor(state, dtype=torch.float32)).argmax())


class TabularAgent:
    def __init__(self):
        self.q = np.zeros((9, ACTIONS))
        self.visits = np.zeros((9, ACTIONS), dtype=np.int64)

    @staticmethod
    def discretize(features):
        improvement = min(2, int(features[2] * 3))
        stagnation_count = round(features[1] * STAGNATION_THRESHOLD)
        stagnation = 0 if stagnation_count == 0 else (1 if stagnation_count < 10 else 2)
        return improvement * 3 + stagnation

    def act(self, state, epsilon, rng):
        unvisited = [a for a in range(ACTIONS) if self.visits[state, a] == 0]
        if unvisited:
            return unvisited[0], "tabular"
        if rng.random() < epsilon:
            return int(rng.integers(ACTIONS)), "explore"
        return int(np.argmax(self.q[state])), "tabular"

    def update(self, state, action, reward, next_state, done):
        self.visits[state, action] += 1
        alpha = max(1.0 / self.visits[state, action], ALPHA_FLOOR)
        target = reward if done else reward + GAMMA * self.q[next_state].max()
        self.q[state, action] += alpha * (target - self.q[state, action])


def dqn_action(dqn, features, epsilon, rng):
    if rng.random() < epsilon:
        return int(rng.integers(ACTIONS)), "explore"
    return dqn.best_action(features), "dqn"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["dqn", "dual"], required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()

    torch.set_num_threads(1)
    torch.manual_seed(args.seed + 3)
    rng = np.random.default_rng(args.seed + 2)

    dqn = DoubleDQN()
    tabular = TabularAgent()
    warmup_end = WARMUP_FRACTION * args.budget
    training_start = None
    previous = None

    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        kind, evaluations = parts[0], int(parts[1])
        reward = float(parts[2]) * REWARD_SCALE
        features = np.array([float(x) for x in parts[3:3 + STATE_SIZE]])
        tabular_state = TabularAgent.discretize(features)
        done = kind == "end"

        if previous is not None:
            last_features, last_tabular_state, last_action = previous
            dqn.store(last_features, last_action, reward, features, done)
            if args.mode == "dual":
                tabular.update(last_tabular_state, last_action, reward, tabular_state, done)
            dqn.train(rng)

        if done:
            break

        if training_start is None and dqn.ready():
            training_start = evaluations

        epsilon = EPSILON_START * max(0.0, 1.0 - evaluations / args.budget)

        if args.mode == "dqn":
            if evaluations < warmup_end:
                action, source = int(rng.integers(ACTIONS)), "random"
            else:
                action, source = dqn_action(dqn, features, epsilon, rng)
        else:
            if training_start is None:
                beta = 0.0
            elif warmup_end <= training_start:
                beta = 1.0
            else:
                beta = min(1.0, max(0.0, (evaluations - training_start) / (warmup_end - training_start)))
            if rng.random() < beta:
                action, source = dqn_action(dqn, features, epsilon, rng)
            else:
                action, source = tabular.act(tabular_state, epsilon, rng)

        previous = (features, tabular_state, action)
        print(f"{action} {source}", flush=True)


if __name__ == "__main__":
    main()
