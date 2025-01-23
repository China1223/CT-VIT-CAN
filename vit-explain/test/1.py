import torch

print(torch.__version__)
print(torch.cuda.is_available())

a = torch.tensor(9.,requires_grad=True)
b = torch.tensor(2.,requires_grad=True)
c = torch.tensor(3.,requires_grad=True)

y = 3*a**2 + 4*b**2 + 5*c**2

autograd = torch.autograd.grad(y, [a, b, c])

print(autograd)