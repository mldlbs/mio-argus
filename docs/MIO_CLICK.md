# mio-click：单步点击定位（两个臂）

> 状态：**可用，但范围很窄**。这是本项目唯一能拿出去用的产物。
> 最新限制依据：`results/computer_use/M4C_RESOLUTION_CEILING.md`、`results/paper/H_STATUS_REPORT.md`。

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

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-04 | v1.0 | 臂 A；20 条自检 13/20（496ms）；三条禁用边界 |
| 2026-12-07 | v2.0 | 新增臂 B（Florence-232M，2px/0.8s）；`--out` 与 `--arm`；边界依据更新到 768 架构固定与 0/192 |
