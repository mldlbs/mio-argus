# 混合点击器操作指南（一页）

> 适用：**受控/固定界面用快臂，其它一律回退**。所有数字来自本机实测，来源见文末。
> 不是"通用 GUI 助手"——真实 GUI 的精度上限由慢臂决定（**26px 口径 29.2%**）。

---

## 1. 规则

```
截图 + 指令
   └─ 10⁸ 学生（Florence-232M，0.8–1.0 s）
        ├─ confidence_lp ≥ −0.50 → 采纳（受控界面：12/12、2px）
        └─ 否则 → 拒答，转慢臂（Qwen3-VL-8B 原生：真实 GUI 29.2%、约 11 s）
```

- `confidence_lp` 来自**同一次推理**的生成概率，零额外成本；
- 拒答时工具会输出 `accepted:false` 与 `fallback`，**不会**给一个看起来像坐标的错值。

## 2. 实测错误率（阈值 −0.50）

| 错误类型 | 实测 |
|---|---|
| **误拒**（受控界面被拒） | **0 / 132 = 0%**（最差一条 lp=−0.391，距阈值 0.109） |
| **误收**（真实 GUI 被采纳） | **11 / 192 = 5.7%** |

## 3. 精度与成本

| 场景 | 单臂 | 混合 |
|---|---|---|
| 受控界面（Tk） | 10⁸：12/12、**1.0 s** | 12/12、1.0 s |
| 真实 GUI（QGIS 192 条） | 8B 原生：**29.2%**、~11 s；UGround：0.0%（26px）/35.4%（51px）、21.1 s | **≈29.2%**、约 11 s + 1 s |

## 4. 阈值怎么选

| 阈值 | 误拒 | 误收 | 适合场景 |
|---|---|---|---|
| −0.45 | 0%（余量 0.06） | 更低 | 慢臂便宜、不能错 |
| **−0.50（默认）** | 0% | 5.7% | 快臂便宜、慢臂贵 |
| −0.60 | 可能开始误拒 | 很低 | 只要"绝不误报" |

改阈值：`mio_click.ROUTE_THRESHOLD`（或传入自定义 ckpt 自行封装）。

## 5. 命令

```powershell
# 快臂（受控界面）
$env:PYTHONPATH='experiments\computer_use\timm_stub'; $env:TRANSFORMERS_OFFLINE='1'
artifacts\audit_env\Scripts\python.exe experiments/computer_use/mio_click.py `
  --arm florence --route --image shot.png --instruction "Click the 'Alpha' button" `
  --screen 2560x1440 --out out.json

# 慢臂（真实 GUI，需另跑 UGround）
python experiments/computer_use/eval_uground_pairs.py --data <pairs.json> --out uground.json
```

## 6. 限制（别越界）

1. 真实 GUI 的 29.2% 是 **8B 原生在 48 条 QGIS 留出**上的数字（`E9_SLOW_ARM.md`），其中 **17.7% 目标在截图里不可见**；
2. 混合精度 ≈ 慢臂精度（29.2%），**不是** 40%——早先那个 40% 来自另一个数据集（已在 E9 更正）；
3. 受控界面的 12/12 只覆盖 Tk（6 个文字按钮、随机布局）；窗口平移会掉到 9/12；
4. 不能用它做多步规划；无 GUI 点击恢复前，在线多步实验仍被阻塞。

## 7. 来源

`E4_RESULTS.md`（AUROC 1.00）· `E6_ROUTE_BATCH.md`（阈值校准）· `E7_ROUTER_ERRORS.md`（两种错误率）·
`M2S_RESULTS.md`（12/12、2px）· `M2R_RESULTS.md`（UGround 40%）· `M1D_DATA_QUALITY.md`（17.7% 不可见）

## 8. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-07 | v1.0 | 一页指南：规则、错误率、阈值取舍、命令、限制 |
