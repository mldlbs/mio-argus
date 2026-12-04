# E1 · 阶段评估：能主张什么、不能主张什么、下一步前置

> 日期：2026-12-04　范围：2026-11-19 → 2026-12-04 的全部实验（P2–P9、M1–M3、D1–D2、M2-Tk 系列）。
> 用途：一次说清"现在成立的事实"与"为什么原始主张测不了"。每条都指向可复现文件。

---

## 1. 原始主张与现状

> **H**：存在 10⁷–10⁸ 的接地策略，使长任务上 (a) `S_small ≥ S_large`（10¹⁰）、(b) 成本更低、(c) 比值随步长上升。

| 条件 | 现状 |
|---|---|
| (a) 精度 | 只在**单步、固定布局、对手 2B** 上成立（47.8% vs 42.1%） |
| (b) 成本 | **成立**（0.21s vs 21.1s，1/100） |
| (c) 随步长上升 | **从未测**（需要指令条件化 + 多步 runner，两者都缺） |

## 2. 现在能主张的（详见 `CLAIMS_v2.md`）

| # | 主张 | 一句话证据 |
|---|---|---|
| C1 | 固定布局上 220M 的位置先验赢过 2B（9×、1/100 成本） | 216 清单按目标 47.8% vs 42.1% |
| C2 | 指令条件化只在「少词表 + 固定布局」成立 | 11 指令 47.1%；53 指令 19.3% |
| C3 | 三种数据捷径（读坐标 / 常数点 / 位置先验） | 见 C3 表，均可复现 |
| C4 | 负损失、加数据、换头、加分辨率——都没用 | D2/M1-d/M1-e/P3 |
| C5 | **UI 接地训练 > 参数量** | 232M Florence 0/12、7B 0/12、2B UGround 12/12 |
| C6 | 本项目主干缺「文字外观 ↔ 词」对齐 | fused 指令 14.7% / 图像 0.24%；随机布局 0/12 |
| C7 | 原始主张现在**无法检验** | 两端都没有合格臂 |

## 3. 不能主张的（写死）

| 不能说 | 原因 |
|---|---|
| 小模型能全面超过大模型 | 只在固定布局、对手 2B、单步 |
| 220M 能做任意 GUI 的 grounding | 随机布局 0/12，cell = 瞎猜 |
| 「指令理解」 | 学的是位置先验（C6） |
| crossing 成立/不成立 | 10⁸ 与 10¹⁰ 两端都缺 |

## 4. 每个缺口的前置条件（重启清单）

| 缺口 | 前置 | 量级 |
|---|---|---|
| 10⁸ 会读字的臂 | 用 UI 接地数据训练一个 10⁸ 模型（无现成可选） | ≥1000 屏 UI 接地标注 |
| 10¹⁰ 对照臂 | 8B 级模型能稳定输出坐标（HF 原生 + 官方 grounding 模板） | 1 次环境搭建 + 验证 |
| 多步闭环 | T1–T5 任务族（`docs/M2_TASK_SPEC.md`）+ 能执行任务的臂 | 已有 Tk 任务族，缺臂 |
| 指令条件化的宽词表 | 同一文本在多屏多位置出现的数据 | ≥50 屏 / ≥200 指令 |

## 5. 复现（关键命令）

```powershell
# C1：216 清单按目标
python experiments/computer_use/eval_resolution.py --env real --res 768 `
  --ckpt artifacts/checkpoints/inloop_p3_patch768.pth --head patch `
  --out results/computer_use/a2_p3_768.json
python experiments/computer_use/score_by_target.py --pred results/computer_use/a2_p3_768.json

# C2：宽词表跟随
python experiments/computer_use/eval_fanout.py --ckpt artifacts/checkpoints/inloop_m1e_mlp.pth `
  --head patchmlp --res 448 --data results/computer_use/m1d_val.json --split all `
  --out results/computer_use/m1d_val_eval.json

# C5/C6：可控 UI（脚本/模型）
python experiments/computer_use/m2_loop_tk.py --arm script --trials 3
python experiments/computer_use/m2_loop_tk.py --arm model --head patchmlp --res 448 `
  --ckpt artifacts/checkpoints/inloop_m1e_mlp.pth --trials 6
```

## 6. 建议的下一阶段（三选一）

| 选项 | 内容 | 价值 | 成本 |
|---|---|---|---|
| **A. 自建 10⁸ UI 接地数据** | 用 Tk/QGIS 自动生成 ≥1000 屏、训练一个会读字的 10⁸ 模型 | 唯一能把 10⁸ 档做出来的路 | 高（数据引擎 + 训练） |
| **B. 修 10¹⁰ 对照** | 让 8B 稳定出坐标，先让「大臂」可用 | 让对照成立的一半 | 中（环境） |
| **C. 工程化收口** | 把已成立的 C1–C6 做成可交付的自动化（如"固定布局点击器"） | 立刻可用 | 低 |

**建议 C → B → A**：先用已成立的能力做出可用产物，再补对照，最后再谈 10⁸。

## 7. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-04 | v1.0 | 收口：H 三条件现状、C1–C7、不能主张的四条、四个缺口的前置、复现命令、下一阶段三选一 |
