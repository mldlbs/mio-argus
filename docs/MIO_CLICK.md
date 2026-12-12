# mio-click：单步点击定位（两个臂）

> 状态：**可用，但范围很窄**。这是本项目唯一能拿出去用的产物。
> 最新限制依据：`results/computer_use/M4C_RESOLUTION_CEILING.md`、`results/paper/H_STATUS_REPORT.md`。

## 0. 已验证范围（2026-12-12 收口，数字都可追）

| 场景 | 能力 | 证据 |
|---|---|---|
| **12 标签受控界面**（4×3、裁剪 1000×520） | **H=1/2/4/6**；H=6 两批合计 **21/24 = 88%**、步级 **98%**（600–611 全中、900–911 是 9/12）；**0.45–0.56 s/步**；全离线 | `M9_RESULTS.md`、`M15_DEMO.md` |
| **30 标签受控界面**（6×5、裁剪 1072×508） | 离线 **76.8% ± 1.0**；在线（早停 ckpt，n=36）**H=1 83% / H=2 67% / H=4 53%**；与 8B 原生（n=24）差 **+8 / 0 / −9pt** | `M8`、`M13`、`M14_RESULTS.md` |
| 单步定位误差 | 命中时中位 **1–2 px** | `M9_RESULTS.md` |
| 路由 | `--advise-horizon H`：**H≤2 用快臂、H≥3 用慢臂**（H=4 时差 9pt，但延迟差约 30×）；`--threshold` 可改（单域建议 −0.60） | `M4HY`、`M5C`、`M14_RESULTS.md` |

**两条硬边界（别越界）**

1. **真实 GUI 结构性关闭**：目标铺满整屏 ⇒ 裁剪只能 1.17× < 1.4× 门槛（`M3G_RESULTS.md`、`C13`）；
2. **单卡混合延迟不可判**：两臂同驻 12 GB 卡时慢臂调用慢 5 倍（70–106 s vs 12.5 s），
   成本结论只能停在分解式（`M5_LATENCY.md`）。

---

## 1. 它能做什么

给定**一张截图 + 一句指令**，输出一个点击坐标（归一化 + 像素）+ 延迟。

```powershell
# 臂 A（默认）：本项目 ViT+GPT-2+LoRA，固定布局（QGIS/notepad 一类）
python experiments/computer_use/mio_click.py --image shot.png `
  --instruction "Click the '确定' button" --screen 2560x1440

# 臂 B：微调后的 Florence-2-base（232M），受控界面（文字清晰、布局随机）
$env:PYTHONPATH='<timm_stub>'; $env:TRANSFORMERS_OFFLINE='1'
artifacts\audit_env\Scripts\python.exe experiments\computer_use\mio_click.py `
  --arm florence --image shot.png --instruction "Click the 'Alpha' button" `
  --screen 2560x1440 --out out.json
```

加 `--out` 可避免中文在控制台被截断导致 JSON 失效。

输出示例（臂 B，自检 2px）：

```json
{"arm": "florence-232M", "point_px": [907.5, 333.4], "latency_ms": 775.9, ...}
```

## 2. 实测

| 臂 | 场景 | 命中@26px | 中位误差 | 延迟 |
|---|---|---|---|---|
| A `patch-220M` | 216 清单（QGIS 固定布局，按框） | 13/20 = 65%（前 20 条） | — | 496 ms |
| B `florence-232M` | Tk 受控界面留出（12 条） | **12/12** | **2 px** | ~0.8 s |
| B `florence-232M` | 真闭环（Tk，seeds 21–24） | **24/24** | — | 0.9 s/步 |

对照：UGround-2B 在 Tk 上 12/12（7px）；Qwen3-VL-8B 11/12（7px）。

## 2.1 置信度路由（`--route`，仅臂 B）

臂 B 会用**同一次推理**产生的平均 token 对数概率判断"这单我有没有把握"：

```powershell
artifacts\audit_env\Scripts\python.exe experiments/computer_use/mio_click.py `
  --arm florence --route --image shot.png --instruction "..." --out out.json
```

| 域 | `confidence_lp` | `accepted` |
|---|---|---|
| 受控界面（Tk 留出） | **−0.391 … −0.215** | **true** |
| 真实 GUI（QGIS） | **−1.423 … −0.601** | **false**（并给出 `fallback`） |

阈值 **−0.50**（`results/computer_use/E6_ROUTE_BATCH.md`：Tk 侧最小 −0.391、真实 GUI 侧最大 −0.601，
两侧余量各约 0.1；E4 的 AUROC 仍为 1.00）。
被拒时输出 `fallback: UGround-V1-2B (21 s, real GUI 40%)`，即把请求交给慢臂。

实测（本机）：Tk 截图 `accepted=true, lp=-0.215, (908,333) vs 真值 (909,335)`；
QGIS 截图 `accepted=false, lp=-0.941`。

## 3. 适用边界（硬性）
**能用**

- 固定布局 + 可见文字（臂 A）；
- 受控界面、文字清晰、按钮/菜单项（臂 B）；
- 单步点击（不做多步规划）。

**不能用**

| 情况 | 证据 |
|---|---|
| 真实 GUI 的小控件（约 20px 高） | Florence 微调 **0/192**；分块、0.77B 也都 0/192 |
| 提高输入分辨率来救 | Florence 的 768 是**架构固定**：1024 输入直接 CUDA 断言 |
| 图标按钮（名字不可见） | `帮助 0/31`（216 清单） |
| 任意新应用/随机布局 | 臂 A 会退化成位置先验（M2-i 0/12） |

## 4. 为什么不做成"通用 CUA"

需要的是**更高的有效分辨率**，而不是更大的模型：
0.23B 与 0.78B 在同一 768 输入下都 0/192；而 2–8B 区间的对比显示
**UI 域训练比规模更重要**（2B 接地模型 40% > 8B 通用 29.2% > 3B 通用 0%，见 `CLAIMS_v2.md` C10）。

再加参数在本机也不可行：≥0.78B 全量微调 90 分钟跑不完一个 epoch（>4.9 s/步）。

## 5. 复现附录

### 5.1 环境

| 项 | 值 |
|---|---|
| 主环境 | Python 3.12，`transformers 5.15.1`（用于 8B / Qwen2.5-VL 推理、`mio_click` 臂 A） |
| **Florence 环境** | `artifacts/audit_env`（`transformers 4.51.3` + `bitsandbytes 0.50.2`） |
| timm 桩 | **仓库内** `experiments/computer_use/timm_stub`（Florence 远程代码需要 `timm.layers`，pypi 装不上） |
| 权重 | `artifacts/computer_use_inloop/florence_tk/final.pth`（232M，Tk 108 对 / 20 ep / 12 min） |

### 5.2 臂 B 的最小复现（自检 2px）

```powershell
$env:PYTHONPATH='experiments\computer_use\timm_stub'
$env:TRANSFORMERS_OFFLINE='1'
artifacts\audit_env\Scripts\python.exe experiments/computer_use/mio_click.py `
  --arm florence `
  --image "C:\Users\gf191\AppData\Local\Temp\opencode\m2_shots\tk_122049.png" `
  --instruction "Click the 'Alpha' button" --screen 2560x1440 `
  --out results/computer_use/mio_click_smoke2.json
```

预期：`point_px ≈ (907.5, 333.4)`，真值 `(909, 335)` ⇒ **2px**，延迟约 0.8s。

### 5.3 重新训练臂 B（可选）

```powershell
$env:PYTHONPATH='experiments\computer_use\timm_stub'; $env:TRANSFORMERS_OFFLINE='1'
artifacts\audit_env\Scripts\python.exe experiments/computer_use/finetune_florence_tk.py `
  --dataset tk --mode train --epochs 20
```

数据：`artifacts/computer_use_inloop/tk_layouts/demo.json`（120 对，20 布局）+ `results/computer_use/m2i_splits.json`（18 训练 / 2 留出）。

## 6. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-04 | v1.0 | 臂 A；20 条自检 13/20（496ms）；三条禁用边界 |
| 2026-12-07 | v2.0 | 新增臂 B（Florence-232M，2px/0.8s）；`--out` 与 `--arm`；边界依据更新到 768 架构固定与 0/192 |
