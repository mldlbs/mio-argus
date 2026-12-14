# M77 预注册：**wide 线的重采**（12-15 的第二个采集位）——「wide 更难」待判

> 日期：2026-12-14（准备完成；若 12-15 有两个采集名额，先 distinct30、再 wide）
> 闸门：不是记分板格子——**检验「wide 词表更难」是否只是裁切假象**
> `expected_delta:` 修好并按 620/dy62 训练后，wide 线应从 76.7% 升到 85–90%，与 distinct 线同一水平
> `stop_rule:` 若 wide 修好后仍 ≤80% 而 distinct ≥85%，则「wide 确实更难」成立（-5pt 以上）；若两者都 ~86%，判"无差别"
> 成本：**1 次采集（21 布局）** + 1 次训练（约 27 分钟）+ 2 次评测

## 1. 依据（`M74`）

| 线 | 表面 26px 命中（n=60） | 剔除 ny≥0.8 的行后 |
|---|---|---|
| distinct30 | 76.7% | **93.8%** |
| **wide** | **76.7%** | **95.8%** |

wide 的 12 个坏行**全部**落在 ny 0.8–0.9，而 ny≤0.7 的 48 行只错 2 行。
两批数据**都越界**（`M73`），所以「wide 更难」目前**没有证据**。

## 2. 采集与训练（与 M62 同一套）

```powershell
python experiments/computer_use/capture_distinct30.py --labelset wide --tag wide2
python experiments/computer_use/finetune_florence_tk.py --mode train --dataset tk_wide2 `
  --crop "161,227,1072,620" --crop-follow --crop-dy 62 --seed 1
```

（驱动已支持 `--labelset wide --tag wide2`，干跑验证：30 行、跨度 395、PASS。）

## 3. 判据（锁定）

| 结果（wide2 新数据，n=60，26px） | 判定 |
|---|---|
| **≥85%** | 「wide 更难」**不成立**（与 distinct 同水平）⇒ 主张层改写，词表前缀族不是障碍 |
| 80–85% | 差距 ≤5pt ⇒ 记"轻微"差异，不称障碍 |
| **<80%** 且 distinct2 ≥85% | **「wide 确实更难」成立**，记为词表属性（与 `C2` 的旧版一致） |

## 4. 风险

1. 12-15 若只有 2 个采集位且都给了别的用途，本条顺延；
2. wide 词表 30 词里含 "Copy All"/"Paste Special" 等长词，字号 9 下可能挤压 ⇒ 先用闸门验跨度；
3. 单种子、单 ckpt。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-14 | v1.0 | 预注册：wide 线重采（`--labelset wide --tag wide2`）；判据 ≥85% ⇒ "wide 更难"不成立；<80% 且 distinct ≥85% ⇒ 成立 |
