# M573 预注册（H' Phase-2 选项 A 数据规模第二阶段：seed62 新任务 20 个/应用 × 3 训练应用 Scribus v1/Inkscape v7/Blender v1；0 训练；3 次 live 采集 ~30 分钟）

> 日期：2026-12-25（今日训练 2 次/14.78 分钟，上限 600；采集 3、cap null；本步 **0 训练**，3 次 live 采集；墙钟 ≤60 分钟）
> 背景：M571 显示约 2× 数据（129→253 样本）使 GIMP 留出误差降约 2.2–2.6×（key MAE 6.95→3.15、exact 0.20；像素视觉 2.64→1.03 px、键当量 12.55→4.75、≤1 键 0.05），但严格精确率仍低。本步继续选项 A：复用 M570 已验证 seed61 采集脚本生成 seed62 版本（SEED=62；输出 `results/computer_use/m573_{scribus,inkscape,blender}_seed62_collection.json`；数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/{scribus_v1,inkscape_v7,blender_v1}_seed62`；scratch `m573_*`；**不改 seed60/seed61 数据，GIMP 留出不动**）；Task A 协议同前（pre/target_template/stepXX_post/noop_01/undo 5 帧类型；冻结 M550 边界忽略检测器校验/重复检查排除 intentional noop==post 与 pre==undo）；采集前确认桌面会话 OK、无残留应用进程、QGIS canonical；每应用记录 valid/20、新样本数（pre+post，预计 +~124）、检测器 tol 内率、重复、秒数、残留 pid、QGIS canonical；**判定 573-collect-ok = 3 应用各 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok；否则 partial 如实记录**；0 训练；随后 M574 用合并 seed60+61+62（预计 ~377 样本）重训两表示检验趋势是否延续。
> `moves:` H' Phase-2 Option A 数据规模 stage 2：采集 seed62 60 个新跨应用任务（3 训练应用；0 训练）。
> `expected_delta:` m573 JSON + M573_RESULTS.md：seed62 valid/20 各应用（预计 ~59–60 valid、~124 新样本 → 合并 ~377）、检测器校验、耗时、环境；GOAL v2.91；changelog v3.18；判定 573-collect-ok/partial；0 训练。
> `stop_rule:` ≤60 分钟 live；0 训练；新数据仅 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/*_seed62` 与 `results/computer_use/m573_*`；不改 seed60/61 数据或 GIMP 留出；仅终止自有 app pid；恢复/核验 QGIS canonical；中断保存部分 JSON；桌面不可用则中止记录 needs_desktop；每应用仅一轮不无限重试。

## 1. 判定（锁定）
- **573-collect-ok**：Scribus/Inkscape/Blender seed62 各 20/20 valid、JSON 保存、无残留、QGIS canonical ok；
- **partial**：某应用 <20 valid（如实记录，可用任务继续）；**fail**：桌面不可用等无法采集。

## 2. 边界
- 仅数据采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；不宣称 H' 或任意界面已解。
