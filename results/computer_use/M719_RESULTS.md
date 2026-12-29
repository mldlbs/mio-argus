# M719 结果：live screenshot-only 闭环第 3 次尝试 **partial（0/3 严格按脚本；但后验分析发现恢复其实成功——pixdiff uint8 减法回绕测量 bug）**——pred_in_gt 6/9（媒体 3/3、视图 3/3、帮助 0/3）；popup 反馈 9/9、Esc 后 popup_after_esc 0/9；保存截图的后验 float 像素比较 mean|Δ|=0.0396–0.0412 (<0.05) → 恢复实际通过

> 日期：2026-12-29（M718 hover 残差假设；M719 移鼠标到 (1280,720) 后仍报 pd_restore 0.258–0.270；后验检查发现 `M247.pixdiff(np.asarray(uint8))` 在 uint8 上做 `a-b` 溢出回绕，真实 float mean|Δ| 仅 0.040）
> 成本：0 训练/0 采集；live 68.9s；桌面 OK；仅自己 VLC 进程清理。

## 1. 结果（`experiments/computer_use/m719_live_screenshot_restore_fixed.py` → `results/computer_use/m719_live_screenshot_restore_fixed.json`）
| 目标 | pred_in_gt | popup 反馈 | popup_after_esc | 脚本 pd_restore（uint8 bug） | 后验 float mean\|Δ\|（base vs restore 截图） | 秒 |
|---|---:|---:|---:|---:|---:|---:|
| `帮助(H) Alt+H` | 0/3（pred [142,38]） | 9/9 中 3/3 popup=1 | 0/3 | 0.264/0.263/0.263 | **0.0405–0.0411 (<0.05)** | infer 0.46–0.71 |
| `媒体(M) Alt+M` | **3/3**（pred [38,38]） | 3/3 popup=1 | 0/3 | 0.270/0.270/0.270 | **0.0409–0.0412 (<0.05)** | infer 0.45–0.48 |
| `视图(I) Alt+I` | **3/3**（pred [366,34]） | 3/3 popup=1 | 0/3 | 0.258/0.259/0.259 | **0.0396–0.0405 (<0.05)** | infer 0.45 |
- 诊断：`M247.pixdiff(a,b)=float(np.abs(a-b).mean())` 对 **uint8** 数组 `a-b` 会下溢回绕（如 -5→251），产生 0.26 虚假大差异；改用 float32 后真实差异仅 0.0396–0.0412 <0.05，且 popup_after_esc=0 全 9/9 → **恢复实际成功**；M718 的 0.186–0.274 同理是 uint8 回绕伪差，非 hover 残差。
- 按后验修正：M719（及 M718）实际 operational_complete=9/9、restored=9/9；严格成功（要求 pred_in_gt 且 opened 且 restored）= **6/9**（媒体 3/3、视图 3/3、帮助 0/3）→ 2/3 目标达标（但脚本当时按 uint8 判据报 0/3）。
- 诚实边界：脚本原判 partial；后验测量 bug 修正需 live 重跑确认；帮助目标模型定位 0/3 真实失败；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M720，0 训练；live 3 目标×3 trials；预注册）
- **M719 测量修复重跑**：同 M718/M719 三目标×3 trials，修复 `pixdiff` 输入为 `np.float32`（或 `M673.stable_shot` 风格 float 数组），其余不变（Esc 后移鼠标中性→等 0.8s→float pd_restore；成功 = pred_in_gt 且 menu_opened 且 restored<0.05）；预期 restored 9/9、严格成功媒体 3/3/视图 3/3/帮助 0/3 → `720-ok`（≥2/3 目标 ≥2/3 严格成功）；若确认则截图-only 闭环（0.45–0.5s 推理 + 通用 popup/像素反馈）在 2/3 目标上成立，帮助目标错位记录为模型边界；0 训练/0 采集。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M719：live screenshot-only 第 3 次 **partial 0/3（uint8 pixdiff 回绕测量 bug）**（pred_in_gt 6/9：媒体 3/3、视图 3/3、帮助 0/3；popup 9/9，popup_after_esc 0/9；后验 float mean\|Δ\| 0.0396–0.0412 <0.05 → 恢复实际成功；68.9s 0 训练/0 采集；下一步 M720 float32 修复重跑） |
