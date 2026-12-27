# M658 预注册（修改后批准：离线合成视觉+动力学环境 M658 + 传统视觉算法与在线系统辨识基线；不训练 80M、不做 RL/蒸馏；0 采集/0 训练）

> 日期：2026-12-27（应用户修改意见：结束 five_12345 训练路线保留为基线；M658 仅建合成视觉与动力学环境 + 独立机制留出 + 真实训练 App 动力学差异检测 + 传统 OpenCV 对齐基线与固定/最小二乘在线辨识基线；**不**启动 80M 训练、RL 元学习、教师蒸馏，不用 seed60/61/62 选模型）
> - 交付 1：`experiments/computer_use/m658_synth_env.py`
>   - 视觉渲染：392×248 画布，随机背景/纹理/噪声/压缩、随机工具条/面板/浮层、随机高饱和目标（形状/颜色/饱和度/大小/旋转/局部外观变形/抗锯齿/模糊）、随机缩放系数（对应 px_per_key 0.10–0.60 图像 px/键）、随机位移 0.2–60 键；
>   - 动力学：`按键 k → 屏幕位移 = 响应函数(k; g, dynamics)`；**仿真机制留出（holdout mechanics）**：非线性/长按加速（k^p，p∈[0.7,1.5]）、边界饱和裁剪（靠近文档边界时位移截断）、缩放依赖增益、截图/渲染时序抖动（延迟一帧/残影/重复帧概率）、目标被遮挡/浮层覆盖、目标局部形变；base 机制为线性离散步进 + 轻噪声；
>   - 生成 base 2000 对 + holdout 600 对（PNG + manifest：精确解析标签 d_norm、px_per_key、true_keys、机制参数）；独立机制留出只用于检测仿真偏差，不用于训练；
>   - 真实训练 App 动力学差异检测：读取非 GIMP 训练域采集（m545/m547/m549/m570/m573/m646/m647/m648；硬断言无 gimp），测量真实 px_per_key 分布、位移-按键剂量线性度 R²、重复/延迟帧比例、目标外观变化，并与合成 base/holdout 对比报告差异；
>   - 在线系统辨识基线（合成环境 base 与 holdout 机制，20 任务/套或 100 episodes）：对照 **M565 固定探测（k=5，若 Δ<0.6 再探 5）** vs **最小二乘在线辨识（一次性/多次探测 LS 估计 g=(Σk·Δ)/(Σk²)）**，随后按剩余位移/估计增益执行 1–2 轮闭环，报 ≤1 键成功率、按键总数、探测次数、增益估计误差；不训练学习型探测策略（留待后续）；
> - 交付 2：`experiments/computer_use/m658_traditional_align.py`
>   - 传统视觉对齐基线（固定算法、不调参）：① 相位相关 `cv2.phaseCorrelate`（灰度+Hanning 窗）；② 模板匹配：冻结 M550 检测器在 target_template 上取目标 bbox，裁剪为模板在 current 上 `cv2.matchTemplate(TM_CCOEFF_NORMED)` 得位移，失败回退相位相关；③ M550 质心差；在合成 base/holdout 与 GIMP seed60/61/62 离线（eval-only；d_true/pkk 同 M657 数据构造）报告视觉 px MAE/max、键当量、≤1 键率、clamp MAE；
> - **判定 658-ok = 合成环境（base+holdout）生成与标签核对 + 真实训练域动力学差异检测 + 固定探测 vs LS 在线辨识基线 + 传统视觉三算法基线（合成两套 + GIMP 三套离线）+ JSON/MD + check_status_numbers 通过**；0 采集、0 H' 训练；GIMP 留出零训练/零调参；Seed 固定可复现；产物写 `artifacts/computer_use/m5v/synth/m658/`（gitignored）与 `results/computer_use/`。

## 1. 判定（锁定）
- **658-ok**：合成环境+留出+真实动力学对比+探测辨识基线+传统视觉基线全部完成并写 JSON/MD，check_status_numbers 通过；
- **partial**：缺项；**fail**：无法生成/评估。

## 2. 边界
- 仅环境建模与简单基线；不训练 80M、不做 RL、不做蒸馏、不选模型于 seed60/61/62；GIMP 仅离线评估不训练/不调参；0 采集/0 训练。
