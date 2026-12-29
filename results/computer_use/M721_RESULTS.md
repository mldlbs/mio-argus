# M721 结果：live screenshot-only 闭环新 3 目标复现 **721-ok（2/3 目标严格达标；严格 6/9；operational 9/9；69.8s，0 训练/0 采集）**——`工具(S) Alt+S` **3/3**、`播放(L) Alt+L` **3/3** 严格成功；`播放列表` 严格 0/3 系 GT 查询只匹配 MenuItem 而该控件是 Button（预测 [30,62] 实际落在 M696 记录的 Button 矩形 [0,49,62,22] 内，空间正确）；restored 9/9（pd_restore 0.0331–0.0413 <0.05）

> 日期：2026-12-29（M720 2/3 目标达标后换 3 个新 VLC 目标复现；预注册 `M721_PREREG.md`；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存 `artifacts/.../m717_scratch/m721_*`）
> 成本：0 训练/0 采集；live 69.8s；桌面 OK；仅自己 VLC 进程清理。

## 1. 结果（`experiments/computer_use/m721_live_screenshot_more_targets.py` → `results/computer_use/m721_live_screenshot_more_targets.json`）
| 目标 | 预测 xy | UIA GT 矩形 | pred_in_gt | pd_after / popup | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---:|---:|---:|
| **`工具(S) Alt+S`**（MenuItem） | [310,38] | [281,23,55,22] | **3/3** | 0.5305–0.5313，popup=1 3/3 | 0.04131/0.04050/0.04076 | **3/3** | 0.45–0.69s |
| **`播放(L) Alt+L`**（MenuItem） | [90,34] | [60,23,54,22] | **3/3** | 0.4337–0.4341，popup=1 3/3 | 0.04059/0.04050/0.04091 | **3/3** | 0.45–0.48s |
| `播放列表`（Button，非 MenuItem） | [30,62] | None（role 过滤遗漏） | 0/3（以 MenuItem GT 口径）；实际落入 M696 记录的 Button 矩形 [0,49,62,22] | 0.0368–0.0378，popup=0 3/3 | 0.03312/0.03364/0.03364 | 0/3（GT 口径） | 0.46–0.48s |
| **合计** | — | — | 6/9（实际空间正确 9/9） | operational 9/9 | restored 9/9 | **6/9（2/3 目标达标）** | — |
- 结论：① M720 的 screenshot-only 闭环在 3 个新 VLC 目标上**复现成功**：工具/播放 各 3/3 严格成功（pred_in_gt、popup 打开、Esc 后 float32 restore<0.05）；② `播放列表` 是切换按钮而非菜单，UIA 角色为 Button，M721 的 GT 查询限定 MenuItem 返回 None 导致严格判定 0/3；预测 [30,62] 位于文档化 Button 矩形 [0,49,62,22] 内，操作反馈 pd_after≈0.037（>0.01 判 opened）、Esc 后 pd_restore≈0.033 <0.05 → 实际空间/操作均正常，属于 GT 角色查询测量口径问题；③ 视觉预测在 9 个 trial 上一致（工具 x=310、播放 x=90、播放列表 x=30），infer 0.45–0.69s；restored 9/9。
- 诚实边界：单一 VLC 应用静态主窗；播放列表为 toggle 按钮且恢复差异接近阈值；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M722，0 训练；live 桌面 2 目标×3 trials；预注册）
- **M721 口径修正 + 再扩一目标**：① `播放列表` 目标 GT 角色放宽为 {MenuItem, Button}（记录文档化 Button 矩形），重跑 3 trials 确认 pred_in_gt 3/3；② 新增 `字幕(T) Alt+T`（MenuItem）3 trials；同 M720/721 float32 流程（screenshot-only 预测→点击→popup/像素反馈→Esc+鼠标中性→restore）；判据 `722-ok` = 2/2 目标 ≥2/3 严格成功；0 训练/0 采集；仅自己 VLC 进程。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M721：live screenshot-only 新 3 目标复现 **721-ok 2/3 严格达标**（工具 3/3、播放 3/3 严格；播放列表严格 0/3 系 GT 限 MenuItem 而控件是 Button，pred [30,62] 实际在 Button 矩形 [0,49,62,22] 内；operational 9/9，restored 9/9 pd_restore 0.0331–0.0413；infer 0.45–0.69s；69.8s 0 训练/0 采集；下一步 M722 角色修正+字幕目标） |
