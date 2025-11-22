from collections import deque
import random

# Define the Grid class
class Grid:
    def __init__(self, x, y, reward, grid_type, actions=None):
        self.x = x
        self.y = y
        self.reward = reward
        self.type = grid_type
        self.actions = actions if actions is not None else ['up', 'down', 'left', 'right']

    def __repr__(self):
        return f"Grid({self.x}, {self.y}, {self.type})"

# Define the MDP Model using Grids
class MDPModel:
    def __init__(self, grid_map):
        self.grid_map = grid_map
        self.states = [(grid.x, grid.y) for row in grid_map for grid in row]
        self.rewards = {(grid.x, grid.y): grid.reward for row in grid_map for grid in row}
        self.actions = {(grid.x, grid.y): grid.actions for row in grid_map for grid in row}

    def get_possible_actions(self, state):
        return self.actions[state]

# Implement the Q-learning algorithm
class QLearning:
    def __init__(self, mdp_model, alpha=0.1, gamma=0.9, epsilon=0.1):
        self.mdp_model = mdp_model
        self.Q = {(state, action): 0 for state in mdp_model.states for action in mdp_model.get_possible_actions(state)}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon

    def choose_action(self, state):
        if random.uniform(0, 1) < self.epsilon:
            return random.choice(self.mdp_model.get_possible_actions(state))
        else:
            q_values = {action: self.Q[(state, action)] for action in self.mdp_model.get_possible_actions(state)}
            return max(q_values, key=q_values.get)

    def update_Q(self, state, action, next_state):
        reward = self.mdp_model.rewards[next_state]
        next_max = max(self.Q[(next_state, a)] for a in self.mdp_model.get_possible_actions(next_state))
        self.Q[(state, action)] += self.alpha * (reward + self.gamma * next_max - self.Q[(state, action)])

    def train(self, episodes, initial_state):
        for _ in range(episodes):
            state = initial_state
            done = False
            while not done:
                action = self.choose_action(state)
                next_state = self.calculate_next_state(state, action)
                done = next_state == (0, 2)  # Assuming (0, 2) is the goal state
                self.update_Q(state, action, next_state)
                state = next_state

    def calculate_next_state(self, state, action):
        # Implement the logic to determine the next state based on the current state and action
        # This is a placeholder implementation
        x, y = state
        if action == 'up':
            return (max(x - 1, 0), y)
        elif action == 'down':
            return (min(x + 1, len(self.mdp_model.grid_map) - 1), y)
        elif action == 'left':
            return (x, max(y - 1, 0))
        elif action == 'right':
            return (x, min(y + 1, len(self.mdp_model.grid_map[0]) - 1))
        return state

# Create a simple grid map for the MDP model
grid_map = [
    [Grid(0, 0, -1, 'normal'), Grid(0, 1, -1, 'normal'), Grid(0, 2, 100, 'goal')],
    [Grid(1, 0, -1, 'normal'), Grid(1, 1, -1, 'normal'), Grid(1, 2, -1, 'normal')],
    [Grid(2, 0, -1, 'normal'), Grid(2, 1, -1, 'normal'), Grid(2, 2, -1, 'normal')]
]

# Instantiate the MDP model using the grid map
mdp_model = MDPModel(grid_map)

# Instantiate Q-learning with the MDP model
q_learning = QLearning(mdp_model)

# Train the Q-learning algorithm
q_learning.train(episodes=1000, initial_state=(0, 0))

# Output the Q-values to see what the algorithm has learned
print(q_learning.Q)
