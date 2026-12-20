# M373 结果：Inkscape v2 采集（`5` Zoom Page + 392×248）**fail 16/30**——13 个任务最大红连通域固定 58,434 px（右侧边缘非 rect，点击未选中→8 步全 dx=0），task 1 红域未找到；16/16 有效任务 1–3 步精确达目标

> 日期：2026-12-20　预注册：`M373_PREREG.md`（collected-ok = ≥27/30 有效轨迹 且 all dx exact 且 30/30 reset 且无残留且 QGIS canonical；partial 22–26；fail <22 或 reset/清理失败）
> 成本：**1 次采集会话（collect 3→4；cap null）、0 训练**；实际墙钟 **614.3s（10.2 分钟，≤20 分钟）**；今日训练预算 **6.0/600 分钟**。

---

## 1. 结果（30 tasks seed 7，不重叠 M369/M371；每 task 点击空白画布 + `5` Zoom Page；保存 392×248 截图；期间 QGIS 最小化结束恢复）

| 指标 | 结果 |
|---|---|
| 有效轨迹 | **16/30**（valid tasks 1–3 步精确到达，err 0.0；以 task03–04/07/09/10/15/16/18/19/21/22/24–28 等为例） |
| 无效轨迹 | **14/30**：task 01 `red_component_not_found`；task 02/05/06/08/11/12/13/14/17/20/23/29/30 共 **13 个**检测到固定 `largest_area=58434`、中心 **[2482,511]**（画面右侧边缘非 rect 红色元素）→ 点击未选中 rect → 8 步方向键全无效果（x 保持 start，dx=0，all_dx_exact=false） |
| 总步数/截图 | 131 步（无效任务各 8 步空转）；PNG 392×248 保存至 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/` |
| 起点重置/清理 | 30/30 reset；remaining_pids=[]；QGIS 恢复后 bridge 核对 scale 318059.20 / canonical extent 未变；无 Inkscape 残留 |
| **判定** | **fail**（16 < 22；all_dx_exact=false） |

- **根因诊断**：`largest_red_component` 在整窗可见区域搜索红色（R>150,G<90,B<90），部分 task 启动后最大的红连通域是边缘 UI/其他红色元素（固定面积 58,434 px、中心 x≈2482 接近右缘）而非 rect；点击该中心不选中 rect，后续方向键无效。有效任务的红色区域面积/中心均不同（60,665–180,602 px；中心 x 346–1540）且全部成功。
- 生成的 v2 PNG/manifest 保留于 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v2/`（部分可用）；不用于训练（待重采干净 30 tasks）。

## 2. 边界

- 采集失败（阈值未达）；不宣称 v2 数据可用；0 训练；QGIS canonical 已核验；无用户文件改动。

## 3. 下一步（`M374`：修复采集脚本并重采——**中心裁剪区域红连通域定位** + **点击选中校验** + 记录窗口 rect，30 新 tasks seed 8，输出到 `sprint2_inkscape_arrow_v3/`）

- 修复：
  1. 红连通域检测仅在窗口**中心裁剪区**（可见区 x∈[8%,92%], y∈[8%,88%]）搜索，避免左右/上下 UI 红元素（如右侧 58,434 px 组件）；记录窗口 rect/crop/中心；
  2. 点击前记录，点击后做**选中校验**：按 Right 1 → Ctrl+S → 解析 rect@x，若未 +2 则重定位点击最多 2 次；确认选中后按 Left 1 回起点（核对 x=start）；若仍失败该 task 记 invalid（不再空转 8 步）；
  3. 30 新 tasks（seed 8；排除 M369/M371/M373 对）；392×248 截图；collected-ok ≥27/30 & all dx exact & resets 30/30 & no leftover & QGIS canonical；墙钟目标 ≤15 分钟；0 训练、1 次采集（cap null）。
- 成功 → M375 用 v3 数据训练 392×248 像素策略 v2（同 129,024 参数架构；learnable held-out x MAE ≤1.0 单位；partial ≤2.0）→ M376 live 复测。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M373：Inkscape v2 采集 fail 16/30（13 任务误检右缘 58,434px 红组件→8 步空转；task1 红域未找到；16/16 有效任务精确；614.3s；1 采集、0 训练；QGIS canonical）；下一步 M374 中心裁剪+选中校验重采 v3 |
