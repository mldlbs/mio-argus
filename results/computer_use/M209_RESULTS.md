# M209 结果：256 crop（3×）GT 监督 refiner 把 cascade 从 33.8% 提到 **49.5%**（oracle 49.0%）；partial 通过

> 日期：2026-12-16　预注册：`M209_PREREG.md`（强通过 cascade ≥50% 且 oracle-inside ≥70%；30–50% partial；<30% fail）
> 成本：**0 采集**；256 crop Florence 特征缓存 98.1s + 4 个头 2.6 分钟；今日训练预算 **24.5/600 分钟**

---

## 1. 结果（216 行真实 QGIS 冻结集，4 task 组 LOOCV；coarse 复用 M208 out-of-fold 预测）

| 指标 | M208 | **M209** | 教师参考 |
|---|---|---|---|
| coarse-only | 40.3% | 40.3%（同 M208） | A1 43.1% |
| oracle refiner（raw） | 16.7% | **33.8%** | — |
| **oracle-inside**（目标在 256 crop 内的 n=149） | — | **49.0%** | A3u 62.5% |
| **cascade** | 33.8% | **49.5%**（+15.7pt） | A3u 62.5% |
| cascade（目标在 student 256 crop 内，n=177） | — | **60.5%** | — |

**逐 task 组**：

| task 组 | n | coarse | **cascade** | oracle raw | oracle-inside (n) | inside-student n |
|---|---|---|---|---|---|---|
| w26_v2_r00 | 34 | 50.0% | **70.6%** | 47.1% | 66.7% (24) | 31 |
| w26_v2_r01 | 34 | 58.8% | **73.5%** | 52.9% | 78.3% (23) | 31 |
| w27_r00 | 74 | 40.5% | **39.2%** | 24.3% | 35.3% (51) | 57 |
| w27_r01 | 74 | 27.0% | **39.2%** | 28.4% | 41.2% (51) | 58 |

- 预注册判定：cascade **49.5%** 落在 30–50% **partial**（距强通过 cascade 50% 仅 0.5pt；但 oracle-inside 49.0% <70%，未强通过）。
- 设变：仅 refiner 改为 256×256 crop→768（cell≈10.7 图像 px），监督改为纯 GT 目标（audit rect 中心 + m1d GT，确定性 ±100px 偏移）；pointer/超参与 M208 完全相同；coarse 直接复用 M208 out-of-fold 点。
- 关键观察：在 target 落进 256 crop 的 177 行里 refiner 达到 **60.5%**（接近教师 A3u 62.5%）；cascade 上限受 coarse 几何限制（177/216=81.9% 行目标在 crop 内），49.5% = 0.819×0.605。两个 w27 组 refiner 偏弱（~40%）。

## 2. 边界与诊断

- 仅 216 行 / 4 task 组 / 单 QGIS；refiner 训练用 GT（与教师点不同监督），教师 A3u 62.5% 仍为 active-zoom 上限参照；
- 失败主因分层：
  1. **几何覆盖**：39/216 行 coarse 预测离目标 >128px，256 crop 装不下目标（必 miss）；可加 **512/多尺度 fallback** 或 crop 选择；
  2. **refiner 精度**：在 crop 内仍有 39.5% miss（w27 两折只 ~35–41%），jitter 均匀 ±100 可能让训练分布比实际 coarse 误差更宽/或指针头容量不足；可校准 offset 分布 / 加中心样本 / 多尺度 ensemble；
- 本结果仍非闭环、未做 UIA/环境反馈；部署参数同 M208 ≈130M；不作对外主张。

## 3. 下一步（`M210`，partial 分支：多尺度/校准/置信度 fallback）

- 先做 M209 错误分析（按 coarse 误差、目标在 crop 位置、指令类别、w27 组差异）；
- 预注册一个多尺度/校准试点：**256 + 512 双尺度 refiner 或 coarse 周围 shift 多 crop 投票 + 置信度 fallback**（若 refiner 对当前 crop 不自信则回退/再裁），在不改 coarse 的前提下冲 cascade ≥55%、oracle-inside ≥65%；
- 若仍 <50% 则记录；不重复 M209 同配置加 epoch。仍 0 采集；预算剩余 ~575 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0 | M209 256crop(3×)+纯 GT 监督 refiner：cascade 33.8→49.5%，crop 内条件 60.5%，oracle-inside 49.0%；partial；瓶颈为 coarse 几何覆盖（177/216 in crop）与 w27 refiner 精度；下一步多尺度/校准/fallback |
