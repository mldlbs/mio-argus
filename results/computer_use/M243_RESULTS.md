# M243 结果：可逆 toggle 假设失败（`Show Spatial Bookmarks` **不是 checkable toggle**）——状态改变成功但同按钮无法恢复，0/1 后中止

> 日期：2026-12-17　预注册：`M243_PREREG.md`（5 trials；≥4/5 strong、3/5 partial、≤2/5 fail；恢复失败立即中止并 blocker）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **33.5 秒**（计 0.6 训练分钟）；脚本运行约 **0.93 分钟**；今日训练预算 **13.7/600 分钟**、采集 **1/2**。

---

## 1. 发生的事（状态改变成功，但当前按钮不可逆）

- 第 1 trial：
  - 基线 235 候选，top1=`Show Spatial Bookmarks`（rect `[656,49,32,31]`，点击点 `(672,64.5)`，selected=True/safe/clicked，enabled=True）；
  - 点击后 1.0s：**状态改变成功** —— 全屏像素平均绝对差 `0.4216`、候选 key 对称差 **42**；变化为 Browser 树 `Spatial Bookmarks` 展开（新增 `Project Bookmarks`/`User Bookmarks`，相关树项坐标移动；候选池 235→237）。不是误点（安全白名单/坐标正确）；
  - 再点同一按钮后：`pixel_diff_restore=0.4206`、`key_symdiff_restore=42`，**未恢复基线**；1 次 recovery 点击后仍 `restored=False`（同按钮继续显示/展开，不关闭）；
  - 按预注册 stop rule（恢复失败立即中止）停止，未继续剩余 trials；结果 `n=1, full_success=0, state_changed=1, restored=0, verdict=fail`。
- 根因（bridge 环境反馈确认）：`Show Spatial Bookmarks` 是 **QAction(checkable=False, checked=None)**，语义为“显示/展开 Spatial Bookmarks”，**不是可逆 checkable toggle**；而真正可逆的是 bridge 列出的 checkable actions（如 `Temporal Controller` checkable=True checked=False、`Show Map Tips` checkable=True checked=True、`Show Unplaced Labels` 等）。
- 环境恢复：发现 Browser 树 `Spatial Bookmarks` 被展开后，通过点击该 TreeItem 并 `Left` 折叠，候选池恢复 **235**（基线）；无文件/项目修改；bridge ping ok、无遗留对话框。

## 2. 判定与边界

- 预注册判定 **fail**（恢复失败/≤2/5）；记录 blocker：**M243 的“同按钮可逆 toggle”假设错误**（按钮 checkable=False，点击只展开/打开，不关闭）；不是策略选错或观测问题（top1/坐标/像素/候选变化均正确）；
- 状态改变检测有效（像素差 0.4216、42 键变化、Bookmarks 相关 UI 变化确认），但任务定义需改为真正 checkable 的动作并通过环境状态验证 `checked` 翻转/恢复；
- 0 采集、未重训 Florence；本轮仅 1 trial（预注册允许恢复失败立即中止）；0.6 训练分钟已计。

## 3. 下一步（`M244`：真正的可逆 checkable toggle）

- 用 bridge 环境反馈的 `checkable/checked` 状态定义可逆任务：目标 `Temporal Controller`（实测 `checkable=True, checked=False`，在 live 候选池/action 中）；预注册 5 trials：
  - 基线读取 bridge `structure` 中 `Temporal Controller` 的 `checked`（应 False）；
  - 指令 `Click the 'Temporal Controller' button`（安全白名单仅该控件）；优化观测 `fast_obs` 评分/点击 top1；
  - 等待 1.0s，读取 bridge `structure` 验证 `checked` 翻转为 True（状态改变）；记录像素差/候选变化；
  - 同指令/同按钮再点，等待 1.0s，验证 `checked` 回到基线 False 且像素/候选恢复（或 checked 恢复即可，如面板视觉有差异另行报告）；
  - 5 trials：完整成功 ≥4/5 strong、3/5 partial、≤2/5 fail；恢复必须 5/5，否则 blocker；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.6 分钟；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M243：Show Spatial Bookmarks 点击后状态改变成功（pd 0.4216、keysdiff 42；Browser Spatial Bookmarks 展开）但同按钮（checkable=False）无法恢复，0/1 中止；手动点 TreeItem+Left 折叠恢复基线 235；blocker：任务假设错误；下一步 M244 用真正 checkable 的 Temporal Controller 以 bridge checked 状态验证可逆 toggle |
