# M547 结果：H' Phase-1 Inkscape v7 Task A 采集 **collected-ok**——20/20 有效、5 类帧齐全（104 PNG/84 唯一；20 dup 全为有意 noop==final post；0 意外 dup）、无残留、QGIS canonical ok；tol=0.002 下 correct 17/20（max diff 0.0036），tol=0.004 校准可 20/20 + FPR 2.89%；485.8s；0 训练/1 采集

> 日期：2026-12-24（今日训练 0/600 分钟；采集 1→2，cap null）　预注册：`M547_PREREG.md`（547-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post 有意相同）+ 无坏图/意外 dup + 无残留 + QGIS canonical ok）
> 成本：**0 训练**、1 次采集会话（485.8s = 8.10 分钟 ≤30 分钟）。

---

## 1. 采集结果（`experiments/computer_use/m547_phase1_inkscape_collect.py`；Inkscape v7 20 任务 seed60 与 m544 dry-run 同一生成器；显式 fullscreen/'5' 校准 viewport 协议；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7/`，gitignored）

| 指标 | 结果 |
|---|---|
| n_tasks / n_valid | 20 / **20**（reset/selection/success/template 全 ok） |
| n_steps | 24 |
| n_pngs / n_unique / 总 dup 组 | 104 / 84 / 20 |
| intentional noop==final post / accidental dup | **20 / 0** |
| bad_png / frame_types_ok | 0 / **True**（pre/target_template/post/noop/undo 齐全） |
| remaining_pids / QGIS canonical | [] / **ok**（脚本经 bridge 恢复 canonical） |
| 墙钟 | 485.8s（8.10 分钟） |

## 2. 通用像素校准（截图 only，无每应用 headless parser）

| 指标 | 结果 |
|---|---|
| 最终帧 vs 目标模板中心差（n=20） | 中位 **0.0**、max **0.00361**（归一化宽度） |
| 共享默认 tol=0.002（沿用 Scribus 校准） | Inkscape correct **17/20 = 0.85**（3 任务超阈），wrong-template FPR 7/380 = 1.84% |
| Inkscape 阈值扫描 | tol=0.003: correct 0.90/FPR 2.89%；**tol=0.004: correct 20/20=1.0 / FPR 11/380=2.89% ≤5%**；tol=0.005: FPR 3.68%；tol=0.008: FPR 5.26% >5% |
| noop diff / changed diff / undo diff（中位） | **0.0** / **2.28** / **0.574** |

- 判定 **547-collect-ok**：20/20 有效、5 类帧齐全、无坏图、无意外 dup（20 组 dup 全为有意 noop==final post）、无残留进程、QGIS canonical ok。
- **校准提示（下一动作）**：共享 tol=0.002 对 Inkscape 只有 85% correct（目标模板与最终帧为两次启动截图，像素量化差异 max ~0.0036）；Inkscape 上 tol=0.004 可 20/20 且 FPR 2.89%；需与 Scribus 一起做**跨应用联合校准（tol=0.004 检查两应用 FPR）**后再更新 helper 默认值（不得用 GIMP 留出调阈）。

## 3. 边界

- 1 次 Inkscape 采集会话（0 训练）；目标模板仅作视觉输入；校准仅训练应用（Scribus/Inkscape）；GIMP 留出零接触；Blender 待采；单模板 Task A。

## 4. 下一步（`M548`：Scribus+Inkscape 跨应用联合校准接受与 helper 更新——只读/脚本准备，0 采集/0 训练）

- 预注册草案：只读脚本重算 M545 Scribus + M547 Inkscape 的阈值表，检验共享 **tol=0.004** 在两训练应用上均 correct 20/20 且 all-pairs wrong-template FPR ≤5%；更新 `m544_phase1_collect_prep.py generic_success` 默认 tol 0.002→**0.004**（记录跨应用校准依据）；写 `M548_RESULTS.md`；changelog v2.93；GOAL v2.65；**548-ok = 联合校准表写入 + helper 默认更新 + 编译/dry-run + check_status_numbers 通过**；0 训练/0 采集/不启动应用；随后 M549 采集 Blender（训练第三应用）+ M550 采集 GIMP（留出）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M547：H' Phase-1 Inkscape Task A 采集 **collected-ok**（20/20 有效、104 PNG/84 唯一、dup20 有意 noop==post、0 意外 dup、无残留/QGIS canonical ok；tol=0.002 correct 17/20 → tol=0.004 20/20/FPR 2.89%；485.8s；0 训练/1 采集） |
