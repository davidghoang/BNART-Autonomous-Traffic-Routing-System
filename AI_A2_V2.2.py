import pandas as pd
import numpy as np
import random
from io import StringIO

class Grid:
    def __init__(self, x, y, reward, grid_type, actions=None):
        self.x = x
        self.y = y
        self.reward = reward
        self.type = grid_type
        self.actions = actions if actions is not None else ['up', 'down', 'left', 'right']

class QLearningAgent:
    def __init__(self, grid, learning_rate=0.1, discount_factor=0.9, exploration_rate=0.1):
        self.grid = grid
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.state_space_size = len(grid) * len(grid[0])
        self.action_space_size = len(grid[0][0].actions)
        self.q_table = np.zeros((self.state_space_size, self.action_space_size))

    def get_state_index(self, x, y):
        return x * len(self.grid[0]) + y

    def choose_action(self, state):
        q_values = self.q_table[state, :]
        
        if random.uniform(0, 1) < self.exploration_rate:
            # Exploration: choose a random action
            return random.choice(range(self.action_space_size))
        else:
            # Exploitation: choose the action with the highest Q-value
            return np.argmax(q_values)

    def update_q_table(self, state, action, next_state, reward):
        current_q_value = self.q_table[state, action]
        best_next_q_value = np.max(self.q_table[next_state, :])
        new_q_value = (1 - self.learning_rate) * current_q_value + \
                      self.learning_rate * (reward + self.discount_factor * best_next_q_value)
        self.q_table[state, action] = new_q_value

    def is_valid_move(self, current_x, current_y, next_x, next_y):
        # Check if the move is within the grid bounds and does not transpose a building
        return 0 <= next_x < len(self.grid) and 0 <= next_y < len(self.grid[0]) and self.grid[next_x][next_y].type == 1

    def train(self, episodes):
        for i in range(episodes):
            # Reset the environment to a random initial state
            x = random.randint(0, len(self.grid) - 1)
            y = random.randint(0, len(self.grid[0]) - 1)
            state = self.get_state_index(x, y)

            while True:
                # Choose an action
                action_index = self.choose_action(state)
                action = self.grid[x][y].actions[action_index]

                # Take the action and observe the next state and reward
                # Check if the move is valid based on the constraint
                next_x, next_y = x, y
                if action == 'up':
                    next_x = min(len(self.grid) - 1, x + 1) if self.is_valid_move(x, y, x + 1, y) else x
                elif action == 'down':
                    next_x = max(0, x - 1) if self.is_valid_move(x, y, x - 1, y) else x
                elif action == 'left':
                    next_y = min(len(self.grid[0]) - 1, y + 1) if self.is_valid_move(x, y, x, y + 1) else y
                elif action == 'right':
                    next_y = max(0, y - 1) if self.is_valid_move(x, y, x, y - 1) else y
                else:
                    print("Action not included")
                    break


                next_state = self.get_state_index(next_x, next_y)
                reward = self.grid[next_x][next_y].reward

                # Update the Q-table
                self.update_q_table(state, action_index, next_state, reward)

                # Check if the episode is done (e.g., reaching a terminal state)
                if self.grid[next_x][next_y].type == 0:
                    break

                # Update the current state
                state = next_state
                break

    def find_optimal_path(self, start_x, start_y, dest_x, dest_y):
        current_x, current_y = start_x, start_y
        state = self.get_state_index(current_x, current_y)

        path = [(current_x, current_y, 'start')]

        while (current_x, current_y) != (dest_x, dest_y):
            q_values = self.q_table[state, :]
            valid_actions = [i for i, action in enumerate(self.grid[current_x][current_y].actions) if action != 'None']
            valid_actions = list(map(int, valid_actions))  # Ensure the elements are integers
            action_index = np.argmax([q_values[i] for i in valid_actions])
            action = self.grid[current_x][current_y].actions[valid_actions[action_index]]

            print("curr: x, y: ", current_x, current_y)

            # Take the action and move to the next state
            next_x, next_y = current_x, current_y
            if action == 'up':
                if self.is_valid_move(current_x, current_y, current_x, current_y+1):
                    next_y += 1
                else:
                    self.grid[current_x][current_y].actions.remove('up')
                    print("no more up")
            elif action == 'down':
                if self.is_valid_move(current_x, current_y, current_x, current_y+1):
                    next_y -= 1
                else:
                    self.grid[current_x][current_y].actions.remove('down')
                    print("no more down")
            elif action == 'left':
                if self.is_valid_move(current_x, current_y, current_x-1, current_y):
                    next_x -= 1
                else:
                    self.grid[current_x][current_y].actions.remove('left')
                    print("no more left")
            elif action == 'right':
                if self.is_valid_move(current_x, current_y, current_x+1, current_y):
                    next_x += 1
                else:
                    self.grid[current_x][current_y].actions.remove('right')
                    print("no more right")
            else:
                print("Action not included")
                break


            print("action:", action)
            print("next: x, y: ", next_x, next_y)

            state = self.get_state_index(next_x, next_y)
            path.append((next_x, next_y, action))

            # Check if the episode is done (e.g., reaching a terminal state)
            if self.grid[next_x][next_y].type == 0:
                break

            # Update the current state
            current_x, current_y = next_x, next_y

        return path
    
        

# Sample grid data
csv_data = """X,Y,R,Type
0,0,1,1
0,1,2,1
0,2,1,1
0,3,1,1
1,0,-100,0
1,1,1,1
1,2,-100,0
1,3,1,1
2,0,1,1
2,1,2,1
2,2,2,1
2,3,1,1
3,0,1,1
3,1,-100,0
3,2,1,1
3,3,10,0
4,0,1,1
4,1,1,1
4,2,2,1
4,3,1,1"""

# Read CSV data
df = pd.read_csv(StringIO(csv_data))
#print("here 1")

# Initialize the grid
rows = df['X'].max() + 1
columns = df['Y'].max() + 1
possible_actions = ['up', 'down', 'left', 'right']
grid = [[Grid(i, j, 0, 1, possible_actions) for j in range(columns)] for i in range(rows)]
#print("here 2")

# Update grid properties based on CSV data
for index, row in df.iterrows():
    x = row['X']
    y = row['Y']
    grid[x][y].reward = row['R']
    grid[x][y].type = row['Type']
#print("here 3")

# Initialize the Q-learning agent
agent = QLearningAgent(grid)
#print("here 4")

# Train the agent for a certain number of episodes
agent.train(episodes=1000)

# Find the optimal path from (0, 0) to (3, 3)
start_x, start_y = 0, 0
dest_x, dest_y = 3, 3
optimal_path = agent.find_optimal_path(start_x, start_y, dest_x, dest_y)


# Display the optimal path
print("Optimal Path:")
for step in optimal_path:
    print(step)
