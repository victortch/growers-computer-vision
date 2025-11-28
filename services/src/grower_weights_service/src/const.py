import numpy as np
import torch
from torchvision import transforms

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

TEST_TF = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

K=14


ker4       = np.array([[0,1,0],
                       [1,0,1],
                       [0,1,0]], np.uint8)
