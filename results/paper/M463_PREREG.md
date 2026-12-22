# M463 预注册（Blender 第二任务类型探针——竖直 z 轴移动 G Z dose Enter + headless location.z 校验；0 采集/0 训练）

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，live 可行性探针；墙钟 ≤10 分钟）
> 背景（纠偏）：评审指出任务族仍是单一“水平 x 移动”模板。本步在 Blender 做**第二任务类型探针**：时间/空间上改为竖直 z 轴移动，验证同一像素范式（headless .blend 生成 → GUI 启动 → focus → magenta 检测 → 点击选中 → 按键 G Z dose Enter → Ctrl+S → headless 校验 location.z）是否可行，为是否投资新任务类型数据集提供依据（仅探针，不建数据集/策略）。
> `moves:` 任务族多样性探针：Blender 竖直 z 轴移动任务模板可行性（0 采集，0 训练）。
> `expected_delta:` 写出 `results/computer_use/m463_blender_z_task_probe.json`（生成 blend 校验、GUI 启动/窗口/focus、magenta 检测、点击选中、G Z +2 Enter → location.z 0→2.0 且 x=0、G Z −2 Enter → 回 0.0、无残留 pid、QGIS canonical 恢复）+ `results/computer_use/M463_RESULTS.md`；**判定 463-probe-ok = z 轴位移精确（+2.0 与回 0.0）且 x 未变、无残留、QGIS 恢复**；partial 链路部分；fail 无法完成或无 z 移动链路；0 训练/0 采集。
> `stop_rule:` 本轮探针 ≤10 分钟；0 训练/0 采集（不保存数据集截图）；仅临时 .blend 于 `artifacts/computer_use/m5v/blender_scratch/m463_probe/`；只杀自己启动的 Blender pids；QGIS 用 bridge `win maximize` + `set_extent` 规范恢复并校验 scale/extent；不重训 Florence。

## 1. 判定（锁定）
- **463-probe-ok**：z 位移 exact（0→+2.0，再 −2.0→0.0），x 保持 0，无残留 pid，QGIS canonical 恢复；
- **partial**：部分链路；**fail**：无 z 移动链路或无法完成。

## 2. 边界
- 仅 live 可行性探针；不建数据集/策略/live 评测；0 训练/0 采集。
