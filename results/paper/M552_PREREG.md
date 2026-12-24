# M552 预注册（H' Phase-1 训练脚本准备/预注册——10⁷–10⁸ 参数跨应用双帧策略 + 数据 loader 严格排除 GIMP；只读脚本/dry-run；0 训练/0 采集/0 推理/不启动应用）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 4、cap null；本步 **0 训练、0 采集、0 推理**，只读脚本 + dry-run（参数量/样本计数/输入规格检查）；墙钟 ≤15 分钟）
> 背景：M551 完成全部 4 应用 Phase-1 Task A 数据（训练：Inkscape/Scribus/Blender 各 20 任务；留出：GIMP 20 任务仅评估）。本步写 `experiments/computer_use/m552_phase1_train_prep.py`：定义 **10⁷–10⁸ 参数**双帧策略（输入仅像素：当前截图 3×248×392 + 目标模板 3×248×392 拼接 6 通道；输出统一动作表示：有符号按键 dose（-15..15，可分解为统一 left/right 单键）；不输入应用 ID/单位/数值 x）；验证参数量在 [10⁷,10⁸]；数据 loader 只读训练三应用 `phase1_screenshot_target_v1/{inkscape_v7,scribus_v1,blender_v1}` 的 manifest/PNG，**硬性断言训练文件/manifest 不含 GIMP 路径、不读取 gimp_v1 目录**；样本 = 每个任务 pre 帧 + 每步 post 帧（作为中间状态）配对 target_template，标签 dose 由采集审计 x/target/step_per_key 推导（仅训练标签，非策略输入）；记录样本数/形状/种子/epochs/batch/预算估计（单次≤90min）与同协议 Qwen3-VL-8B 留出对照计划（8B 非 10¹⁰；GIMP 留出仅评估）；输出 `results/computer_use/m552_train_prep_dry.json` + `M552_RESULTS.md`；changelog v2.97；GOAL v2.69；**判定 552-prep-ok = 脚本编译 + dry-run 通过 + 参数量 ∈[10⁷,10⁸] + 训练 manifest 无 GIMP 路径 + check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `moves:` H' Phase-1：准备 10⁷–10⁸ 跨应用双帧策略训练脚本与数据 loader dry-run（只读/脚本准备，0 训练）。
> `expected_delta:` m552 脚本 + m552_train_prep_dry.json（参数量、三应用样本计数、输入形状、无 GIMP 路径证明、预算/epochs 配置）；M552_RESULTS；changelog v2.97；GOAL v2.69；**判定 552-prep-ok**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读脚本编写/编译/dry-run（只读 manifest 元数据与 PNG 路径列表；不加载训练、不训练、不采集、不做模型推理、不启动应用、不读取 GIMP 帧）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **552-prep-ok**：编译通过、dry-run 通过（参数量 10⁷–10⁸、样本计数>0、输入形状正确、GIMP 训练路径=0）+ M552_RESULTS + changelog v2.97 + GOAL v2.69 + check_status_numbers；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 仅脚本/dry-run；0 训练/0 采集/0 推理/不启动应用；GIMP 留出目录不读取不参与训练；M553 正式训练需另行预注册并按预算/单次≤90min执行；样本量小（三应用 ~20 任务/应用）是已知边界，用 pre+post 状态样本扩充并在结果中如实记录。
