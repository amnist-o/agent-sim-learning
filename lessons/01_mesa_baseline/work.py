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

# make market evaluation function for broadcaster
def evaluate_market(beta, d_0, d_1,a_0, a_1, u_off = 0,
                    V = 10, delta = 0.5, t = 4, r = 0.4, F = 0.5):
    u_0 = V-(delta*a_0)- t*((beta-d_0) ** 2)
    u_1 = V-(delta*a_1)- t*((beta-d_1) ** 2)
    choose_0 = (u_0 >= u_1) & (u_0 > u_off)
    choose_1 = (u_1 > u_0) & (u_1 > u_off)
    choose_off = (u_0 <= u_off) & (u_1 <= u_off)
    share_0 = np.mean(choose_0)
    share_1 = np.mean(choose_1)
    share_off = np.mean(choose_off)
    profit_0 = r*a_0*share_0 - F
    profit_1 = r*a_1*share_1 - F
    return {"share_0": share_0, "share_1": share_1,
            "share_off": share_off,
            "profit_0": profit_0, "profit_1": profit_1
            }

# make broadcaster agents
from mesa import Agent, Model
from mesa.datacollection import DataCollector

class Broadcaster(Agent):
    def __init__(self, model, name, d, ads):
        super().__init__(model)
        self.name = name
        self.d = d
        self.ads = ads
        self.share = 0.0
        self.profit = 0.0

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
                 r = 0.4, F = 0.5, u_off = 0.0, seed = 42):
        super().__init__(seed = seed)
        self.V = V
        self.delta = delta
        self.t = t
        self.r = r
        self.F = F
        self.u_off = u_off
        self.ads_max = ads_max
        self.customers = beta

        # Make agents
        self.channel_0 = Broadcaster(self, name = "TV1", d = d_0, ads = a_0)
        self.channel_1 = Broadcaster(self, name = "TV2", d = d_1, ads = a_1)

        self.avg_surplus = 0

        # DataCollector records results when call .collect(self)
        self.datacollector = DataCollector(
            model_reporters = {
                "a_0": lambda m: m.channel_0.ads,
                "a_1": lambda m: m.channel_1.ads,
                "p_0": lambda m: m.channel_0.profit,
                "p_1": lambda m: m.channel_1.profit,
                "share_0": lambda m: m.share_0,
                "share_1": lambda m: m.share_1,
                "CS": lambda m: m.cs,
                "welfare": lambda m: m.welfare,
            }
        )

    def preview_profit(self, channel, ads):
        # agent evaluate the market
        evaluation = evaluate_market()
        # Compute what TV earns with different ads level
        profit = r*ads*self.share - F
        return(profit)

    def update_market(self):
        # Compute parameters update each round: shares, profits, cs, welfare
        # find u0 and u1 first
        u_0 = V-(delta*a_0)- t*((beta-d_0) ** 2)
        u_1 = V - (delta * a_1) - t * ((beta - d_1) ** 2)
        # find number of people choosing each channel
        choose_0 = (u_0 >= u_1) & (u_0 > u_off)
        choose_1 = (u_1 > u_0) & (u_1 > u_off)
        choose_off = (u_0 <= u_off) & (u_1 <= u_off)
        # calculate the shares
        share_0 = np.mean(choose_0)
        share_1 = np.mean(choose_1)
        share_off = np.mean(choose_off)
        # calculate utility, cs, profit, and welfare
        utility = np.maximum(np.maximum(u_0, u_1), u_off)
        cs = np.mean(utility)
        profit_0 = r * a_0 * share_0 - F
        profit_1 = r * a_1 * share_1 - F
        welfare = cs + profit_0 + profit_1
        return {"share_0": share_0, "share_1": share_1,
                "share_off": share_off, "cs": cs,
                "profit_0": profit_0, "profit_1": profit_1,
                "welfare": welfare}

    def step(self):
        self.agents.do("step")
        self.update_market()
        self.datacollector.collect(self)

# run the model
model = TVMarketModel(ads_max = 12.0)
for _ in range(15):
    model.step()

# convert results record to table
history = model.datacollector.get_model_vars_dataframe()
print(history.round(4))

# grab final row
final_row = history.iloc[-1]
print(f"Final prices: {final_row['p_1']:.4f}")

# task 3 - AD cap experiment
result = []
for cap in [2.0, 3.0, 4.0, 6.0]:
    model = TVMarketModel(ads_max = cap)
    for _ in range(15):
        model.step()
    history = model.datacollector.get_model_vars_dataframe()
    result.append(history)

# print all results
print(result)