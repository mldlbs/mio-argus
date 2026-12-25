# M590 结果：路线 B 第三应用 live 采集（Blender seed63 5 色 × 20 任务）**590-fail**——**0/20 valid**：全部任务 `selection_failed`（点击选中失败），仅采到 20 张 target_template PNG；无残留 / QGIS canonical ok；1 次采集用时 1721.0s（28.68 分钟）、0 训练

> 日期：2026-12-25（今日预算：训练 7 次/85.36 分钟 cap 600；采集 8→9、cap null）　预注册：`M590_PREREG.md`（590-collect-ok = 20/20 valid + JSON + 无残留 + QGIS canonical ok；实际 0/20 → **fail**）
> 成本：**1 次 live 尝试（1721.0s = 28.68 分钟）**、0 训练；新目录仅 `blender_v1_colordiverse_seed63`，既有数据/GIMP 留出未动。

## 1. 采集结果（`experiments/computer_use/m589_blender_colordiverse_collect.py` → `results/computer_use/m589_blender_colordiverse_collection.json`）

| 指标 | 结果 |
|---|---|
| valid / n | **0 / 20**（verdict `fail`） |
| 失败模式 | 20/20 `selection_failed`（`move_delta_retry` 5 次 + 回归 5 次后 blend x 未变：如 task1 start 1.0 → x_plus1 1.0、x_back 1.0；task2 start −2.0 → −2.0/−2.0） |
| 采集产物 | 仅 20 张 target_template PNG（`n_pngs=20, n_unique=20`，无 pre/step/noop/undo；`n_steps=0`） |
| target_template 检测 | 冻结/色相无关检测器可检测（单连通域 ≥500 缩放像素：红 2096、蓝 837、绿 529、橙 1221、紫 1312 等；minimum 3000 全分辨率等待通过） |
| 环境 | remaining_pids []、QGIS canonical ok；耗时 1721.0s（28.68 分钟） |

- 失败诊断（只读，不启动 Blender）：target_template 392×248 上仅有 1 个 ≥500 饱和连通域（bbox x=105,w=154,h=167），说明渲染色块饱和度足够；但选择阶段全窗口截图上色相无关 `detect_saturated/wait_saturated` 可能捕获到 Blender UI 中的饱和小元素（缩放后 <500 像素、全分辨率仍 >3000）或点击未聚焦到 cube 视口，造成点击中心非 cube、G X 1 不生效；具体原因需一次小型诊断（裁剪中央视口 / 打印等待检测到的 top 组件）才能确认，未在本步调参。
- 判定 **590-fail**（预注册锁定）：Blender 颜色多样性采集未获有效任务；当前三应用颜色多样性数据仅 Inkscape 49 + Scribus 44（缺 Blender，基础 387+49+44=480 可用但不是完整三应用试点）。

## 2. 边界

- 仅采集尝试（0 训练）；GIMP 留出零训练/零调参；不宣称 H' 或任意界面已解。

## 3. 下一步（`M591`：M590 失败收口 + 路线 B/Phase-2 边界总结与健康检查——报告 §6.3.13 + M486 §8 更新 + 状态/环境核验；只读文档 + 健康检查；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.13（M590 结果 0/20 selection_failed、target_template 可检测、全窗口色相检测疑似 UI 干扰/聚焦问题、耗时 28.68 分钟；并汇总结论：M585 颜色试点 GIMP 退化已提示单应用/局部颜色多样性不足且扰动 OOD；Blender 采集再失败；路线 B 三应用颜色多样性试点暂停，不再重复同一配置；剩余选择：记录 H' 当前负边界，或未来经预注册做视图裁剪检测器诊断+小规模 2 任务试采，或联网预训练骨干/放宽边界）；更新 `M486_CLAIM_GAP_ANALYSIS.md` §8（Blender 失败与路线 B 暂停/边界）；changelog v3.36；GOAL v3.09；`M591_RESULTS.md`；并做只读健康检查（无残留进程、QGIS canonical、unpushed 0、预算/状态一致）；判定 **591-ok = 文档更新 + 健康检查 ok + check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M590：Blender 颜色多样性试点 live 采集 **590-fail**（0/20 valid，全部 selection_failed，仅 20 target_template PNG；target_template 可检测；无残留/QGIS ok；1721.0s；0 训练/1 采集尝试） |
