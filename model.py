
import torch
import torch.nn as nn
from torch_geometric.nn import GCNConv

class SQ_GNN(nn.Module):
    def __init__(self, in_dim, hidden):
        super().__init__()
        self.conv1 = GCNConv(in_dim, hidden)
        self.conv2 = GCNConv(hidden, hidden)

    def forward(self, x, edge_index):
        x = torch.relu(self.conv1(x, edge_index))
        x = torch.relu(self.conv2(x, edge_index))
        return x

class GolemanNN(nn.Module):
    def __init__(self, dim=32, hidden=64):
        super().__init__()
        self.iq = nn.Linear(dim, hidden)
        self.eq = nn.GRU(dim, hidden, batch_first=True)
        self.sq = SQ_GNN(dim, hidden)
        self.oq = nn.MultiheadAttention(hidden, 2, batch_first=True)
        self.nq = nn.Linear(dim, hidden)
        self.fusion = nn.Linear(hidden*5, 1)

    def forward(self, x, seq, edge_index):
        iq = torch.relu(self.iq(x))
        _, h = self.eq(seq)
        eq = h[-1]
        sq = self.sq(x, edge_index)
        oq_in = iq.unsqueeze(1)
        oq,_ = self.oq(oq_in, oq_in, oq_in)
        oq = oq.squeeze(1)
        nq = torch.relu(self.nq(x))
        combined = torch.cat([iq, eq, sq, oq, nq], dim=-1)
        return self.fusion(combined)
