
import torch
from model import GolemanNN

def fitness(out):
    return out.mean() + torch.std(out) - torch.var(out)

model = GolemanNN()
opt = torch.optim.Adam(model.parameters(), lr=1e-3)

for step in range(50):
    agents = 8
    x = torch.randn(agents,32)
    seq = torch.randn(agents,10,32)

    # fully connected graph
    edge_index = torch.combinations(torch.arange(agents), r=2).T

    out = model(x, seq, edge_index)
    fit = fitness(out)

    loss = -fit

    opt.zero_grad()
    loss.backward()

    # meta-learning step (simple adaptation)
    for p in model.parameters():
        if p.grad is not None:
            p.data -= 0.01 * p.grad

    opt.step()

    print("Step", step, "Fitness:", fit.item())
