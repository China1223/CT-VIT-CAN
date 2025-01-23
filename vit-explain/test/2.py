import torch
from torch import nn
from torch.nn import functional as F
from torch import optim
import torchvision
from utils import *

batch_size = 512
#step1 load dataset
# load 手写数字数据集 mnist
train_loader = torch.utils.data.DataLoader(
     torchvision.datasets.MNIST('mnist_data', train=True,download=True,
                                               transform=torchvision.transforms.Compose([
                                                   torchvision.transforms.ToTensor(),
                                                   torchvision.transforms.Normalize((0.1307,), (0.3081,))
                                               ]))
    ,batch_size = batch_size,shuffle = True)
test_loader = torch.utils.data.DataLoader(
      torchvision.datasets.MNIST('mnist_data', train=True,download=True,
                                               transform=torchvision.transforms.Compose([
                                                   torchvision.transforms.ToTensor(),
                                                   torchvision.transforms.Normalize((0.1307,), (0.3081,))
                                               ]))
    ,batch_size = batch_size,shuffle = False)

x,y = next(iter(train_loader))
print(x.shape,y.shape,x.min(),x.max())

class Net(nn.Module):
    def __init__(self):
        super(Net, self).__init__()

        self.fc1 = nn.Linear(28*28, 256)
        self.fc2 = nn.Linear(256, 64)
        self.fc3 = nn.Linear(64, 10)
    def forward(self, x):
        # x:[b,1,28,28]
        #  h1 = relu(xw1 + b1)
        #  h2 = relu(xw2 + b2)
        #  y = xw3 + b3
        # x = x.view(-1, 28*28)
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x
net = Net()
optimier = optim.SGD(net.parameters(), lr=0.01, momentum=0.9)
for epoch in range(3):
    for batch_idx,(x,y) in enumerate(train_loader):
        # x:[512,1,28,28] ,y:[512]
        #[b,1,28,28] -> [b,28*28]
        print(x.shape)
        x = x.view(x.size(0),28*28)
        print(x.shape)
        out = net(x)
        # =>[b,10]
        y_one_hot = one_hot(y,10)
        loss = F.mse_loss(out,y_one_hot)
        optimier.zero_grad()
        loss.backward()
        optimier.step()

        if batch_idx % 100 == 0:
            print(epoch,batch_idx,loss.item())

