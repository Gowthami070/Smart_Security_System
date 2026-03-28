# train_lstm_model.py
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import os

# ------------------------------
# 1. Generate Dummy Sequential Data
# ------------------------------
X = np.random.rand(3000, 5, 4).astype("float32")  # 5 timesteps, 4 features
y = ((X[:, -1, 0] > 0.5) & (X[:, -1, 3] < 0.5)).astype("float32")  # last timestep rule

X_tensor = torch.tensor(X)
y_tensor = torch.tensor(y).unsqueeze(1)

# ------------------------------
# 2. Define PyTorch LSTM Model
# ------------------------------
class IntrusionLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(input_size=4, hidden_size=16, batch_first=True)
        self.fc = nn.Linear(16, 1)
        self.sig = nn.Sigmoid()

    def forward(self, x):
        out, _ = self.lstm(x)
        out = out[:, -1, :]       # last timestep
        out = self.sig(self.fc(out))
        return out

model = IntrusionLSTM()
criterion = nn.BCELoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

# ------------------------------
# 3. Training Loop
# ------------------------------
for epoch in range(5):
    optimizer.zero_grad()
    outputs = model(X_tensor)
    loss = criterion(outputs, y_tensor)
    loss.backward()
    optimizer.step()
    print(f"Epoch {epoch+1}, Loss = {loss.item()}")

# ------------------------------
# 4. Save Model
# ------------------------------
os.makedirs("models", exist_ok=True)
torch.save(model, "intrusion_lstm.pt")
print("✔ intrusion_lstm.pt saved")
