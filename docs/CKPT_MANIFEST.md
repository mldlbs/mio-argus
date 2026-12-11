# 检查点清单（CKPT_MANIFEST）

> 目的：每个 `*.pth` 对应哪次训练、什么配置、产出过什么数字、这个数字现在还算不算数。
> 起因：这条线已经踩过「用同一批留出挑 ckpt，把 37.5% 报成 54.2%」和「`evaluate()` 没走裁剪解码，把 71.7% 报成 0%」两次坑。
> **规则：引用任何检查点的数字之前，先用 `--mode eval --eval-ckpt <权重>` 复算一遍。**

---

## 0. 怎么用这份清单

1. 找权重 → 按目录名查下面的表；
2. 查配置 → 表里有 `--crop / --crop-jitter / --epochs / --seed`；没有记录的标「未记录」；
3. 引用数字 → 先看「状态」列：**可引用 / 仅单次 / 勿引用**；
4. 新增一次训练 → 在本文件加一行（目录、配置、时间、结果文件）。

---

## 1. 12 标签主线（结论仍成立，可引用）

数据：Tk 界面 1000×520，6 或 12 个文字按钮，布局随机。

| 目录（`artifacts/computer_use_inloop/`） | 配置 | 训练 | 离线 | 在线 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| `florence_tk/` | tk，108 对，无裁剪，20 ep | 12-05 02:44 | **12/12，中位 2px** | 闭环 24/24 | `M2S_RESULTS.md`、`m2s_florence.json` | 可引用 |
| `florence_tk_hard/` | tk_hard（12 标签），108 对，无裁剪，20 ep | 12-06 10:30 | 54.2%（13/24），中位 2.4px | — | `M3C_RESULTS.md`、`m3c_florence_hard.json` | 可引用 |
| `florence_tk_hard_crop/` | 同上 + `--crop "120,120,1000,520"` | 12-08 10:23 | **100%** | **75/75/25%**（H=1/2/4） | `M3F_RESULTS.md` | 可引用 |
| `florence_tk_hard_jitter/` | 同上 + `--crop-jitter 120` | 12-08 13:22 | **100%** | **92/92/92%**（n=24）；**92/94/94%**（n=36） | `M3H` / `M3I_RESULTS.md` | 可引用（(c) 的核心证据） |

> `student.pth` 是按留出命中挑的 best；`final.pth` 是最后一轮。引用前确认你用的是哪一个。

---

## 2. 30 标签（训练方差大，**不要引用单次结果**）

数据：6×5 网格、30 个易混标签、字号 9。配置除注明外均为 `--crop "120,120,1000,520" --crop-jitter 120`。

| 目录 | 数据 / 配置 | 训练 | 离线 / 单步 | 在线（H=1/2/4） | 证据 | 状态 |
|---|---|---|---|---|---|---|
| `florence_tk_wide/` | 270 对，20 ep | 12-08 17:33 | 71.7%，中位 2.1px | 42% / — / — | `M3J_RESULTS.md`、`m3j_florence.json` | 仅单次 |
| `florence_tk_wide_m/` | 810 对，20 ep | 12-09 00:34 | 75.0%，中位 2.0px | 75% / 75% / 33%（n=12） | `M3K_RESULTS.md`、`m3k_florence.json` | 仅单次 |
| `florence_tk_wide_l/` | 1080 对，**训练被打断**（ep14，实际用 ep12） | 12-09 04:39 | 73.3%（ep12） | 75/54/67%（n=24） | `M3L_RESULTS.md` | **勿引用**（被打断） |
| `florence_tk_wide_l2/` | 1080 对，完整 15 ep | 12-09 17:36 | 65.0%，中位 1.8px | **58/33/8%**（同配置重训） | `M3L2_RESULTS.md`、`m3l2_florence.json` | 仅单次 |
| `florence_tk_wide_q1/` | 1080 对，15 ep，`--seed 1` | 12-10 00:39 | 73.3% | 7/12 | `M3Q_RESULTS.md`、`m3q_s1.json` | 三次取均值 |
| `florence_tk_wide_q2/` | 同上，`--seed 2` | 12-10 02:59 | 76.7% | 8/12 | `m3q_s2.json` | 同上 |
| `florence_tk_wide_q3/` | 同上，`--seed 3` | 12-10 04:59 | 73.3% | 8/12 | `m3q_s3.json` | 同上 |
| `florence_tk_wide_s/` | 1080 对，`--crop-follow`（每张按自身窗口 1072×508）+ `--crop-jitter 24`，15 ep，`--seed 1` | 12-10 16:18 | `final.pth` **71.7%**；`student.pth` **0%（解码 bug）** | 56/25/11%（n=36） | `M3S_A_RESULTS.md`、`m3s_a_heldout.json` | 仅单次 |

**30 标签的正确写法（2026-12-12 更新）**：离线 **76.8% ± 1.0**（三种子 × eval30 n=360、留出早停、极差 1.9pt，`M8_RESULTS.md`）；旧的「H=1 ≈ 64%（58–67%，极差 8pt）」已作废——那是坏仪器 + 单点 checkpoint 的数字。
**不要写**「30 标签 75%」——那是 `wide_l` 一次被打断训练的结果，重训即掉到 58/33/8%。

另：`M3S_CROP_AUDIT.md` 记录固定框 `120,120,1000,520` 装不下 30 标签网格（80% 目标在框内），
30 标签的在线数字有一个约 80% 的人为天花板。

---

## 3. 真实 GUI（路线已关闭，仅留档）

| 目录 | 配置 | 训练 | 结果 | 证据 | 状态 |
|---|---|---|---|---|---|
| `florence_qgis/` | QGIS 1102 对，232M，无裁剪 | 12-05 07:33 | 0/192 | `M2V_RESULTS.md` | 已关闭 |
| `florence_qgis_tiles/` | 同上 + 3×3 分块 | 12-06 01:30 | 0/192；给对块仍差 284px | `M2V2_RESULTS.md` | 已关闭 |
| `florence_qgis_large/` | 0.78B 全量 / 冻结视觉塔 | 12-07 02:18 | 0/192（`m2v_florence.json` 记 1.04%） | `M4A_RESULTS.md` | 已关闭（本机不可训） |

---

## 4. 历史自建模型（不要用于新实验）

`artifacts/checkpoints/*.pth`（约 30 个，各 ≈841MB，2026-09-13 → 2026-12-04）是 Florence 之前的
自建 ViT + GPT2 / LoRA 检查点，已被 `florence_*` 线取代。

- 用途：只作为历史证据，对应 `CLAIMS_v2.md` C3–C6 与 `M1*/M2I*` 文档；
- 不要用它们跑新实验：输入规格、标签格式都与 Florence 线不同；
- 其中的 `*_smoke_*`、`w30_*` 是中间试验品，可随时删除。

---

## 5. 三个已知的坑（引用数字前先对照）

| 坑 | 现象 | 正确做法 |
|---|---|---|
| **解码没走裁剪** | 训练日志 `held-out hit=0.000 median≈830px`，而实际是 71.7% | `evaluate()` 必须用 `crop_box_for()` 还原坐标；以 `--mode eval` 复算为准（见 `M3S_A_RESULTS.md`） |
| **用留出挑 ckpt** | 37.5% 被报成 54.2% | 报无偏值时用 `final.pth`，或另留一批不参与挑选 |
| **未固定种子** | 30 标签同配置重训，H=4 在 8%–67% 之间 | 训练加 `--seed`，结论写成「均值 ± 极差」 |

---

## 6. 复算命令

```powershell
# 用指定权重在留出集上复算（不要看训练日志里的 held-out，可能是解码 bug）
python experiments\computer_use\finetune_florence_tk.py `
  --mode eval `
  --dataset tk_hard `
  --work artifacts\computer_use_inloop\florence_tk_hard_jitter `
  --crop "120,120,1000,520" `
  --eval-ckpt student.pth
```

```powershell
# 在线 H 曲线（会重启应用并换种子）
python experiments\computer_use\m3e_online.py `
  --arm florence --crop "120,120,1000,520" --horizon 4 --trials 12
```

---

## 7. 维护

- 每完成一次训练，在 §1 或 §2 加一行：目录、配置、时间、离线、在线、证据；
- 配置以命令行参数为准，不要凭记忆写；
- 目录时间可用 `Get-ChildItem artifacts -Recurse -Filter *.pth | Sort LastWriteTime` 核对。

## 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-10 | v1.0 | 首版：12 标签主线 4 个、30 标签 9 个、真实 GUI 3 个、历史自建模型一组；附 3 个坑与复算命令 |
