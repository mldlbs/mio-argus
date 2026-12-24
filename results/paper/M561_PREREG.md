# M561 预注册（H' Phase-2 选项 C：通用视觉反馈控制器只读可行性/协议——M550 检测器 + 通用截图差探测 + 视觉伺服离线模拟；0 训练/0 采集/0 推理/不启动应用）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集、0 推理**，只读图像/统计；墙钟 ≤15 分钟）
> 背景：M560 推荐先做 Option C 通用视觉反馈控制器（0 训练候选）：用冻结 M550 通用检测器（忽略贴边饱和连通块）+ 通用截图差反馈；本步只读离线模拟/可行性分析：在 M545/M547/M549/M551 Phase-1 帧上计算 current/target 对象中心、所需像素位移、由 pre→post 帧对模拟“单键探测”得到像素/键（仅离线模拟 live 一键探测；标签仅用于评分/验证），模拟视觉伺服预测总 dose 与最终中心误差（冻结 tol=0.004），并按应用汇总；**GIMP 留出仅冻结评估，不用来调检测器/阈值/规则**；同时写出后续 live 协议（GIMP 20 任务：初始截图+目标模板→检测中心→按方向键一次探测位移→计算剩余键数→循环按键至中心匹配→通用检测器判定成功；无每应用 oracle 反馈）；输出 `results/computer_use/m561_generic_visual_servoing_feasibility.json` + `M561_RESULTS.md`；changelog v3.06；GOAL v2.78；**判定 561-ok = 可行统计与 live 协议写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `moves:` H' Phase-2 Option C：通用视觉反馈控制器只读可行性与 live 协议（0 采集/0 训练/0 推理）。
> `expected_delta:` m561 JSON/MD：四应用对象检测率、px/key 分布、模拟 dose exact/hit±1/MAE 与模拟成功（tol 0.004）、GIMP 留出冻结评估、live 协议/kill criteria；changelog v3.06；GOAL v2.78；**判定 561-ok**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读图像/JSON 统计与文档（0 训练、0 采集、不推理、不启动应用）；GIMP 留出不调参；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **561-ok**：可行性统计 + live 协议/kill criteria 写入 JSON/MD + changelog v3.06 + GOAL v2.78 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 仅离线可行性模拟（单模板 Task A、当前高饱和对象/受限截图外观）；模拟 px/key 来自既有 pre/post 帧对 + 审计 dose（仅可行性；live 将用一键探测无需标签）；GIMP 留出冻结；0 训练/0 采集/不启动应用；不宣称 H' 或任意界面已解。
