# Lesson 01: Your First Mesa 3 Model — Strategic Ad Competition
# Read `lessons/01_mesa_baseline/README.md` for the setup, Mesa 3 examples, and check-numbers.
# Write your complete code below, then tell me when you're ready for review!
import numpy as np

# set up parameters
beta = np.linspace(0, 1, 1001)
V = 10.0
delta = 0.5
t = 4.0
F = 0.5
u_off = 0.0

# broadcaster ads parameters
d_0 = 0.25
a_0 = 6.0
d_1 = 0.75
a_1 = 8.0

# make broadcaster agents
from mesa import Agent, Model
from mesa.datacollection import DataCollector

class Broadcaster(Agent):
    def__init__(self, model, name, d, ads, share, profit):
        super().__init__(model)
        self.name = name
        self.d = d
        self.ads = ads
        self.share = share
        self.profit = profit

    def step(self):
        # each step agent pick ads level according to the profit
        candidates = [
            max(1.0, min(self.model.ads_max, self.ads + dp))
            for dp in (-0.5, 0, 0.5)
        ]
        # pick the max profit candidate
        self.ads = max(
            candidates,
            key = lambda p: self.model.preview_profit(self, ads = p),
        )

class TVMarketModel(Model):
    def __init__(self, ads_max = 12.0, step_size = 0.5,
                 V = 10.0, delta = 0.5, t = 4.0,
                 r = 4.0, F = 0.5, u_off = 0.0, seed = 42):
        super().__init__(seed = seed)
        self.ads_max = ads_max
        self.customers = beta

        # Make agents
        self.channel_0 = Broadcaster(self, name = "TV1", d = d_0, ads = a_0)
        self.channel_1 = Broadcaster(self, name = "TV2", d = d_1, ads = a_1)

        self.avg_surplus = 0

        # DataCollector records results when call .collect(self)
        self.datacollector = DataCollector(
            model_reporters = {
                "p_0": lambda m: m.channel_0.profit,
                "p_1": lambda m: m.channel_1.profit,
                "share_0": lambda m: m.share_0,
                "share_1": lambda m: m.share_1,
                "CS": lambda m: m.cs,
                "welfare": lambda m: m.welfare,
            }
        )

    def preview_profit(self, m, ads):
        # Compute what TV earns with different ads level
        earnings = r*self.share - F

    def update_market(self):
        # Compute parameters update each round: shares, profits, cs, welfare
        self.profit =
        self.share =
