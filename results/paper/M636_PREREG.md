# M636 预注册（推理时平移等变 TTA 离线研究：6 checkpoint × seed60/61/62 三套离线集；翻转 TTA + 同步小整数平移 TTA；0 训练/0 采集；~3 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；距 last_run 29 分钟）
> 背景：M634 三套独立 live 任务规格合计 37/60=0.617，失败任务均为 1–2 键边界残差（M626/M628 显示残差预测在 1–2 键边界饱和于 0）；今日训练额度已满；M636 检验**推理时等变增强**能否在零训练下降低残差：对两输入图像（current 与 target）同步做小整数平移（归一化位移 d_true 不变），对每次平移取水平翻转 TTA 并平均，相当于对模型在小平移下的一致性做集成。
> - `experiments/computer_use/m636_translation_tta_study.py`：加载 6 个 checkpoint（seed0..5）；对 seed60（m551 + M565 px_per_key）、seed61（m623，pkk 由采集 pre→final 中心位移/total_dose 估计）、seed62（m632 同估计）三套离线集各 20 任务：pre_png + target_template_png → 冻结 M550 `generic_center` 得 d_true；图像张量 [6,H,W]；同步平移 (dx,dy) 用 replicate padding + crop（max_shift=2，内容平移，两图同移，d_true 理论不变）；
> - 平移集合：`shift0`={(0,0)} 基线（仅翻转 TTA）；`shift5`=shift0+{(±1,0),(0,±1)}；`shift9`=shift5+{(±2,0),(0,±2)}；`shift13`=shift9+{(±1,±1)}；每平移预测 = 0.5*(f(x_shift) − f(flip(x_shift)))/SCALE，平移到集内平均；
> - 平行评估 4 个既有集成（five_12345 为主、six_012345、five_01234、triple_012）× 4 个平移配置（shift0/5/9/13）在三套离线集上的视觉 px MAE/max、键当量 MAE、≤1 键率、clamp ±15 exact/hit±1/MAE，并报与 shift0 基线差；**判定 636-ok = 三套评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型；若平移 TTA 在三套上一致改善（five_12345 视觉与 ≤1 键不劣化且有改善）则 M637 预注册 live 验证；若无改善则记录并停止该方向。

## 1. 判定（锁定）
- **636-ok**：三套（seed60/61/62）评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法评估。

## 2. 边界
- 仅推理时 TTA 研究（0 训练/0 采集）；GIMP 留出不调参；68.5M（5-seed）在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 已解。
