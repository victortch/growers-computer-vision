import logging

import torch
import torch.nn as nn
from const import DEVICE
from torchvision.models import ResNet18_Weights, resnet18

LOGGER = logging.getLogger()



class ResNetRegressor(nn.Module):
    """ResNet-18 backbone + small MLP head for scalar regression."""

    def __init__(self) -> None:
        """Initialization."""
        super().__init__()
        self.backbone = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1)
        in_feat = self.backbone.fc.in_features
        self.backbone.fc = nn.Sequential(
            nn.Linear(in_feat, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.30),
            nn.Linear(512, 1),
        )

    def forward(self, x: object) -> None:
        """Bla.

        Args:
            x:

        """
        return self.backbone(x)


def load_checkpoint(path: str, net: nn.Module) -> None:
    """Bla.

    Args:
        path: a path to checkpoint file
        net: a net module
    """
    ckpt = torch.load(path, map_location=DEVICE, weights_only=True)

    # plain dict or wrapper w/ "state_dict" key – take whatever looks right
    state = ckpt["state_dict"] if isinstance(ckpt, dict) and "state_dict" in ckpt else ckpt

    # If the keys begin with "model." rename → "backbone." to match our class
    if any(k.startswith("model.") for k in state):
        state = {k.replace("model.", "backbone."): v for k, v in state.items()}

    missing, unexpected = net.load_state_dict(state, strict=False)

    if missing:
        LOGGER.warning(f"{len(missing)} weights missing (likely just final FC): {missing[:3]}…")
    if unexpected:
        LOGGER.warning(f"{len(unexpected)} unexpected weights ignored: {unexpected[:3]}…")
