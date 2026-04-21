import numpy as np
import gymnasium as gym
from stable_baselines3 import PPO

class DroneEnv(gym.Env):
    def __init__(self):
        super().__init__()
        self.observation_space = gym.spaces.Box(
            low=np.array([0.0, 0.0, 0.0], dtype=np.float32),
            high=np.array([1.0, 200.0, 50.0], dtype=np.float32),
            dtype=np.float32,
        )
        self.action_space = gym.spaces.Discrete(3)  # 0: Wait, 1: Rotate, 2: Isolate
        self.state = self._generate_random_state()

    def _generate_random_state(self):
        return np.array(
            [
                np.random.uniform(0.01, 0.25),
                np.random.uniform(10.0, 100.0),
                np.random.uniform(0.5, 30.0),
            ],
            dtype=np.float32,
        )
        
    def step(self, action):
        qber, latency, force_g = self.state
        reward = 0

        if action == 2:
            if force_g > 20.0 or qber > 0.15:
                reward += 20
            else:
                reward -= 20
        elif action == 1:
            if 0.05 < qber <= 0.15 or latency > 60.0:
                reward += 10
            else:
                reward -= 5
        else:
            if force_g < 15.0 and qber < 0.05 and latency < 60.0:
                reward += 10
            else:
                reward -= 20

        self.state = self._generate_random_state()
        return self.state, reward, False, False, {}
    
    def reset(self, seed=None):
        super().reset(seed=seed)
        self.state = self._generate_random_state()
        return self.state, {}

class AISecurityAgent:
    def __init__(self):
        print("[AI] Training PPO Defense Agent...")
        self.env = DroneEnv()
        self.model = PPO("MlpPolicy", self.env, verbose=0)
        self.model.learn(total_timesteps=1000)
        print("[AI] Agent Ready.")
        
    def predict(self, qber, latency, force_g):
        observation = np.array([qber, latency, force_g], dtype=np.float32)
        action, _states = self.model.predict(observation, deterministic=True)
        return int(action)