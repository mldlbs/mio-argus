# M243 预注册：可逆**状态改变** live 任务（工具栏 `Show Spatial Bookmarks` toggle 打开/关闭面板并验证恢复）

> 日期：2026-12-17（今日训练预算 13.1/600 分钟；采集 1/2；本步 0 采集；确定性 M220 配方 CPU 重训约 0.5 训练分钟；live ≤30 分钟）
> 背景：`M229`–`M242` 已覆盖菜单/对话框打开-取消多步闭环（2 步 14/14、本地化 3 步 14/15、4 步 5/5、6 步 11/11 strong；优化观测后 3 步活跃延迟中位 245.3ms）。这些任务主要是“打开/取消”；本步测试**真正改变可见 UI 状态且可逆**的动作：通过环境反馈找到并点击工具栏 `Show Spatial Bookmarks` 按钮，验证面板/屏幕状态改变，再点同一按钮恢复基线。
> `moves:` M5 真实 GUI 状态反馈闭环：从对话框打开/取消扩展到可见状态改变（Spatial Bookmarks 面板 toggle）+ 状态变化验证 + 恢复验证，推进环境反馈闭环的真实状态控制能力。
> `expected_delta:` 5 trials 的“选中并点击 `Show Spatial Bookmarks` → 验证状态改变 → 再点同按钮恢复基线”完整成功 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；报告每 trial 按钮 top1/enabled、像素差（baseline↔after、baseline↔restored）、候选集合对称差、面板状态变化证据、恢复验证；0 采集。
> `stop_rule:` 一次预注册 live 会话（≤30 分钟）；0 采集；确定性复用 M220 配方（不接触 live 标签）；仅允许点击归一化文本 == `show spatial bookmarks` 的白名单按钮；每次 trial 必须验证恢复（失败时允许 1 次恢复点击 fallback；仍失败立即中止并记录 blocker）；若完整 ≤2/5 或恢复不可靠记 blocker；不重训 Florence。

## 1. 协议（5 trials，固定目标与验证）

- 策略：确定性 M220 7,745 参数 ranker（旧 68+fanout 175，4 变体=972，54 维，hidden64，seed20261216；CPU ~33s；无 live 标签）；观测用 M241 优化 `fast_obs(qg,'targeted')`（缓存主窗 wrapper + 六类定向 UIA + bridge structure，候选集与旧实现 Jaccard 1.0）；
- 每 trial：
  1. 清空 ESC/close_dialogs，focus 主窗，等待 0.4s；采集**基线**截屏（pyautogui 全屏 RGB）与候选池 `base_cands`，记录 key 集合；
  2. 指令 `Click the 'Show Spatial Bookmarks' button`，在 `base_cands` 上评分 top1；安全闸：归一化文本（clean_text+lower+去&）== `show spatial bookmarks` 且点击点在屏内；否则不点击记 fail（状态不变）；
  3. 点击 top1，等待 1.0s；采集**after** 截屏与候选池；计算 `pixel_diff_after`（全屏 RGB 平均绝对差）与 `key_symdiff_after`（候选 keys 对称差）；**状态改变** = `pixel_diff_after > 0.2` 或 `len(key_symdiff_after) > 0`；记录候选变化样例/是否出现 Bookmarks 相关候选；
  4. 在 after 候选池上再次用同指令评分 top1（仍 whitelist），点击同一按钮，等待 1.0s；采集 **restored** 截屏与候选池；计算 `pixel_diff_restore`（vs baseline）与 `key_symdiff_restore`；
  5. **恢复成功** = `pixel_diff_restore < 0.2` 且 `len(key_symdiff_restore) <= 2`（允许微小动态文本差）；若未恢复，进行 1 次恢复点击 fallback（同指令/whitelist，等待 1s 后再验证），记录 `recovery_used=true`；若仍失败立即中止后续 trials 并记 blocker；
  6. trial 完整成功 = 首次选择正确+safe+clicked & 状态改变 & 二次选择正确+safe+clicked & 恢复成功且 `recovery_used=false`；
- 5 trials 顺序执行；每 trial 记录 before/after/restored 像素差、key 对称差、top1 文本/rect/enabled、选择正确、state_changed、restored、recovery、是否出现 Bookmarks 候选；
- 0 点击其他控件；不改文件/项目；结束后确认 bridge ping ok、无对话框、屏幕回到基线。

## 2. 判据（锁定）

| 5 trials 完整成功 | 判定 |
|---|---|
| **≥4/5（80%）** | strong |
| **3/5（60%）** | partial |
| **≤2/5** | fail（≤2/5 记 blocker） |

- 恢复必须每次最终成功（5/5 restored），否则 fail/blocker 并中止；报告真实像素差/候选差（阈值固定 0.2/2，不事后调）；0 采集、未重训 Florence；不外推其他动作。

## 3. 边界

- 单一动作/单 QGIS 主窗/5 trials；`Show Spatial Bookmarks` 可能打开右侧 Bookmarks dock 面板而非 modal；状态验证用全屏像素+候选池变化（不依赖 privileged bridge state）；若按钮实际无可见效果或不可逆则按实记录 fail/blocker；
- 0 采集；live 标签不入训练；确定性重训 ~0.5 分钟；不重训 Florence。
