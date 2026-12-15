# M103 预注册：**distinct 线的确定性对照**（`M102` 唯一未做的对照）

> 日期：2026-12-15（防抖动窗口内先写预注册；训练等窗口打开）
> 闸门：不是记分板格子——**把 distinct 的确定性基线钉住**，否则“确定性下两条线都稳”缺一半证据
> `expected_delta:` 若 ≥99%，distinct 的 100% 在 math 后端下仍成立，两线在确定性模式下都稳定
> `stop_rule:` 只跑一次（~40 分钟）；跑完确定性基线两条线都齐了，停止方差类工作
> 成本：**0 采集**、1 次训练 + 1 次评测（约 40 分钟；今日已用 392.8 / 600）

## 1. 设计

```
finetune_florence_tk.py --mode train --dataset tk_distinct2 \
  --crop "161,227,1072,508" --crop-follow --seed 1 --epochs 20 --deterministic 1 \
  --work artifacts/computer_use_inloop/florence_tk_distinct2_det_s1
finetune_florence_tk.py --mode eval --dataset eval_distinct2 \
  --crop "161,227,1072,508" --crop-follow \
  --eval-ckpt artifacts/computer_use_inloop/florence_tk_distinct2_det_s1/student.pth \
  --out results/computer_use/m103_distinct_det_s1.json
```

## 2. 对照

| 线 | 不确定模式（已有） | 确定性模式（M102/M103） |
|---|---|---|
| distinct30（n=360） | 100% / 99.7% / 99.4%（3 次独立运行） | **待测** |
| wide（n=360） | 99.7% / 59.4% / 99.7% | **98.9% / 99.2% / 100%** |

## 3. 判据（锁定）

| 结果 | 判定 |
|---|---|
| **≥99%** | math 后端对 distinct 无实质影响 ⇒ 两线确定性基线都稳 |
| 95–99% | 记录小幅下降（与 wide 的 98.9–100% 同区间） |
| **<95%** | math 后端实质改变了 distinct 的结果 ⇒ 之前的 99.4–100% 需注明仅默认后端取得 |

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-15 | v1.0 | 预注册：distinct seed 1 确定性重训 + eval_distinct2；判据三档 |
