"""最小 timm 桩：Florence-2 只用到 timm.layers 的 DropPath / trunc_normal_ / to_2tuple。
（本机无网络装 timm；这些实现与 timm 等价，drop_path_rate=0 时 DropPath 为恒等。）
"""
import math

import torch
import torch.nn as nn


def to_2tuple(x):
    if isinstance(x, (list, tuple)):
        return tuple(x)
    return (x, x)


class DropPath(nn.Module):
    def __init__(self, drop_prob: float = 0.0, scale_by_keep: bool = True):
        super().__init__()
        self.drop_prob = drop_prob
        self.scale_by_keep = scale_by_keep

    def forward(self, x):
        if self.drop_prob == 0.0 or not self.training:
            return x
        keep = 1.0 - self.drop_prob
        shape = (x.shape[0],) + (1,) * (x.ndim - 1)
        mask = x.new_empty(shape).bernoulli_(keep)
        if keep > 0 and self.scale_by_keep:
            mask.div_(keep)
        return x * mask

    def extra_repr(self):
        return f"drop_prob={self.drop_prob}"


def trunc_normal_(tensor, mean=0.0, std=1.0, a=-2.0, b=2.0):
    return torch.nn.init.trunc_normal_(tensor, mean=mean, std=std, a=a, b=b)


def _no_grad_trunc_normal_(tensor, mean, std, a, b):   # 兼容旧接口
    return trunc_normal_(tensor, mean, std, a, b)


__all__ = ["DropPath", "trunc_normal_", "to_2tuple", "_no_grad_trunc_normal_"]
