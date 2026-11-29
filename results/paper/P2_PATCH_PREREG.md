# P2 预注册：文本条件化 patch 头（448 输入）

> 日期：2026-11-29　状态：**判据先锁定，尚未看结果**
> 前置：`A2_SMALL_ARM_RESULTS.md`（F1 臂 26px 0.4%，中位 139px）、
> `UNIQUE_BENCH_RESULTS.md`（常量 6.8%、UGround 44.4%）、`INTERFACE_CEILING.md`（换接口上限 15.7%）。

---

## 1. 要检验的命题

> 把"全局池化向量 → 回归 (x,y)"换成"**文本条件化的 patch 打分 + token 内残差**"，
> 能否突破 patch 尺寸锁定的精度地板？

机制依据（已测）：
- 224 输入时每个 patch 覆盖 **183 屏幕像素**，F1 臂中位误差 **139px** ≈ 1 个 patch；
- 1024 零样本不改善 → 说明瓶颈不是"看不见"，是**读出通路丢掉了空间结构**；
- `w30_spatial768` 的换指令效应 = **0.0000** → 空间头若不接文本，结构上无法用指令。

## 2. 改动（唯一变量）

```python
# 之前（v3）：pooled 768 → MLP → (x,y)
# 现在（patch）：q = W_q·fused_last ; k = W_k·patch ; logits = q·k/√d
#                p = softmax(logits) ; coord = Σ p·center + res(fused_last)·(0.5/g)
```

其余全部不变：同一主干（ViT+GPT2+LoRA）、同一数据、同一划分、同一 loss（CE over cell + 10×Huber）。

## 3. 配置（固定）

| 项 | 值 |
|---|---|
| 模型 | `PatchModel`（`grid_model.py`） |
| 输入 | **448**（patch = 28×28 = 784 token，单 patch ≈ 91 屏幕像素） |
| 数据 | qgis+notepad，2892 行；按 task 切 25%（与 F1 同一 seed 42） |
| epochs / lr / clip / batch | 12 / 1e-4 / 1.0 / 8 |
| 输出 | `artifacts/checkpoints/inloop_p2_patch448.pth` |
| 次数 | **1 次** |

## 4. 判据（先锁定）

| # | 判据 | 阈值 | 类型 |
|---|---|---|---|
| **A** | unique_bench **held-out 266** @26px | **> 6.8%**（常量基线） | 主判据 |
| **B** | 同上 | **≥ 20%**（UGround 的一半） | 成功线 |
| **C** | 图像/文本效应比（G6，84 click） | 两者均 > 0.005 | 必须满足（防单模态） |
| D | 动作 acc | ≥ majority baseline | 必须满足 |
| E | 中位误差 / 13px / 51px / 128px | 报数 | 描述性 |

判定：

| 结果 | 结论 |
|---|---|
| A 且 B 且 C 且 D | **成功**：进入成本轴对照（精度 vs 延迟） |
| A 且 C 且 D（未达 B） | **部分成功**：patch 头有效但不够，评估 1024 输入或更多数据 |
| 不满足 A | **失败**：全局/空间读出都不行 → H-Crossing 关闭，转写负结果 |

## 5. 边界

1. 单次运行、单 seed；266 条 held-out，26px 是归一化容差（≈ 屏幕 26px）；
2. 448 是零起点训练（不是从 224 微调），与 F1 臂不完全同条件；
3. 判据 C 用 216 清单的 84 条 click 做消融，与 A/B 的数据不同，必须分开写。

## 6. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-11-29 | v1.0 | 判据锁定：A(>6.8%) / B(≥20%) / C(双模态) / D(动作) / E(描述)；单次运行，448 输入，patch 头 |
