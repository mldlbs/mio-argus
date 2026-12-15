# M101 预注册：**同种子能否复现**——用 `--deterministic` 跑两次 2-epoch 训练

> 日期：2026-12-15（预算已放宽到 600 分钟/天，本实验约 6 分钟）
> 闸门：不是记分板格子——**先把"仪器不稳"与"模型不稳"分开**（`M98` 发现同 seed 两次 loss 从 ep1 不同）
> `expected_delta:` 若两次 ep1/ep2 loss 完全一致（浮点噪声内），确定性开关可用；否则记录残余随机源
> `stop_rule:` 若两次仍明显不同，不再用"种子"这个词，只报独立运行次数，并把该状态写进 blocker
> 成本：**2 次短训练**（各 2 epoch，约 3 分钟），0 采集

## 1. 依据

`M98`：两次都是 `--seed 2`、同数据、同 crop、同 20 epoch 的配置，但

| epoch | 运行 A | 运行 B |
|---|---|---|
| 1 | 6.2765 | 6.2648 |
| 5 | 1.3518 | 2.3744 |

⇒ 该栈默认**不是确定性的**。已加 `--deterministic`
（`torch.use_deterministic_algorithms(True, warn_only=True)`、`cudnn.deterministic=True`、`benchmark=False`）。

## 2. 设计

同一命令连跑两次（第二次换 `--work` 目录，避免覆盖）：

```
finetune_florence_tk.py --mode train --dataset tk_distinct2 \
  --crop "161,227,1072,508" --crop-follow --seed 2 --epochs 2 --deterministic 1 \
  --work artifacts/computer_use_inloop/det_a      # 第二次 det_b
```

比较两次日志里 `[ep 1] loss=` 与 `[ep 2] loss=` 的数值。

## 3. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 两次 loss 差 **≤1e-4**（相对 1e-6） | 确定性可用 ⇒ 以后"种子"才是有效变量 |
| 差 1e-4 – 1e-2 | 近似确定（残余非确定性算子）⇒ 记录，方差分析需多次运行 |
| **>1e-2** | 仍不可复现 ⇒ 不再用"种子"，只报独立运行次数，写 blocker |

## 4. 风险

1. 2 epoch 太短，差异可能不显现 ⇒ 若两次相同，再用 5 epoch 复核一次；
2. `use_deterministic_algorithms(warn_only=True)` 遇到不支持的算子会**警告而非报错**，需读日志；
3. 确定性可能显著变慢（未测）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 预注册：`--deterministic` 两次 2-epoch 对比；≤1e-4 相对差 ⇒ 可用；>1e-2 ⇒ 停用"种子"表述 |
