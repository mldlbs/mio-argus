# M15：端到端示范记录（12 标签族、H=6、两批种子都报）

> 日期：2026-12-12　性质：在线评测（0 训练）
> 用途：交付物的**一份可核对记录**——命令、逐 trial 输出、汇总数字。

---

## 1. 命令（可直接复制）

```powershell
cd D:\work\code\nanoGPT
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONPATH='experiments\computer_use\timm_stub'
$env:TRANSFORMERS_OFFLINE='1'

# 先探会话（GUI 评测需要醒着的桌面）
python -c "import pyautogui; pyautogui.screenshot(); print('session OK')"

artifacts\audit_env\Scripts\python.exe experiments/computer_use/m3e_online.py ^
  --arm florence --policy fast ^
  --ckpt artifacts/computer_use_inloop/florence_tk_hard_jitter/final.pth ^
  --crop "120,120,1000,520" ^
  --horizon 6 --trials 12 --seed 900 --labelset confusable ^
  --out results/computer_use/m15_demo.json
```

⚠️ **checkpoint 必须是 `florence_tk_hard_jitter`**：同一目录下的 `florence_tk_hard`（无裁剪/无抖动）
在 H=1 只有 3/12，会让人误判"能力崩了"（`M9_RESULTS.md` §2）。

## 2. 两批种子的结果（都报，不挑）

| 批次 | 整任务 | 每步 | 每步耗时 |
|---|---|---|---|
| seeds 600–611（`M9`） | 12/12 = 100% | 72/72 = 100% | 447 ms |
| **seeds 900–911（本次）** | **9/12 = 75%** | 61/64 = **95%** | 558 ms |
| **合计 n=24** | **21/24 = 88%** | **133/136 = 98%** | — |

⇒ 诚实的说法：**12 标签族在 H=6 上 n=24 是 88% 任务成功、98% 步级成功、约 0.5 s/步、全离线**。

## 3. 本次三个失败的 trial（可核对）

| seed | 步 | 失败位置 |
|---|---|---|
| 900 | Open → Paste → Paste Link → Copy All | 第 4 步（Copy All） |
| 902 | Paste Special → Open Recent → Save → Save As → Copy All | 第 5 步（Copy All） |
| 908 | Open Recent | 第 1 步 |

三次失败里两次是 `Copy All`——与 12 标签集里 `Copy / Copy All / Copy As` 同前缀有关
（该族的前缀问题在 30 标签上已被证伪为"非主因"，但在 12 标签的**长尾**上仍是个别来源）。

## 4. 复现要点

- 每步：截图 → 模型 → 点击 → **轮询应用状态确认注册**（最多 2×1.5 s，同点重试一次）；
- 应用窗口用 `SetWindowPos` 钉在 `--pos`；`--crop` 与训练一致（1000×520）；
- 会话锁屏时 `safe_screenshot()` 会在 5 次失败后直接 abort（不会挂 30 分钟）；
- 原始数据：`results/computer_use/m15_demo.json`（含每步 `xy`/`truth`/`arm_used`/`step_ms`）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-12 | v1.0 | H=6 端到端记录：600–611 12/12、900–911 9/12，合计 21/24 = 88%（步级 98%）；列出三个失败 trial 与复现要点 |
