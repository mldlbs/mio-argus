# M345 结果：VS Code 隔离标定重试 **partial**（4s 等待+35%/45%点击+Ctrl+1/Ctrl+End 输入后 scratch 文件仍未改变）

> 日期：2026-12-19　预注册：`M345_PREREG.md`（calibration-ok = render std≥5 且文件含 `M5V_OK`；partial/fail 其他）
> 成本：**0 训练、0 采集**（~15s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（隔离临时 profile `%TEMP%\m345_vscode_*` + `artifacts/computer_use/m5v/vscode_scratch/m345_note.txt`）

| 指标 | 值 |
|---|---|
| 基线文件 | `seed: M5V_BASE\n` |
| 窗口渲染（4s 后） | mean_gray 24.55、**std_gray 29.32**、量化颜色 **897** → render_ok=True（extra_wait=False） |
| 动作 | 点击窗口 35%/45% → [1097,683]；`Ctrl+1`；`Ctrl+End`；输入 `\nM5V_OK`；等 0.6s；`Ctrl+S`；等 1.5s |
| 保存后文件 | 仍为 `seed: M5V_BASE\n`（**contains_token=False、changed=False**） |
| 清理 | remaining_pids=[] |
| **预注册判定** | **partial** |

- **结论**：VS Code 隔离窗口渲染两次均成功（M344 std 22.12/1,214 色；M345 std 29.32/897 色），但两次像素点击+输入+Ctrl+S 均未改动 scratch 文件（M344 中心点击、M345 编辑区点击+Ctrl+1/Ctrl+End 均无效）；原因未定位（可能首启欢迎/信任模态或输入未进入编辑控件/快捷键未触发保存）。**连续 2 次非 ok（M344、M345）→ 按 stop_rule 不再第三次重复同配置；VS Code 隔离 Electron 主场景标定暂挂起，转非地图非 Electron 候选 Inkscape（文档窗+SVG 终局验证）。**
- 0 训练/0 采集；未碰个人 profile/vault/网络/登录；QGIS pid 10408 未触碰；无残留进程。

## 2. 边界

- 未能确认输入/保存链路；VS Code 作为 Electron 候选仍保留（渲染与隔离成功），需后续换方法（如打开工作区命令/窗口消息/诊断）再评；本步未取得文件写入证据。

## 3. 下一步（`M346`：Inkscape 文档窗打开/置前渲染标定 + SVG 终局验证路径）

- 写 M346 预注册：在 `artifacts/computer_use/m5v/` 生成最小 SVG（400×300，含一个 rect）；启动 `Inkscape.exe <svg>`；用 win32gui 找新 pid 文档窗（≤15s），若 rect 偏屏（M343 曾 y>1440）则 `MoveWindow` 移回屏幕内 (80,80,1200,800) 并 `SetForegroundWindow`；等 2.5s 截图统计 render std/颜色 + UIA 2 层具名数；验证 SVG 可被 XML 解析及 `inkscape --query-all <svg>`（只读 CLI）可用；关闭/终止仅本次启动 pid；判据 open-render-ok = 文档窗渲染 std≥5 且颜色>20 且窗口在屏内；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M345：VS Code 隔离重试仍 partial（渲染 std 29.32/897 色；点击 35%/45%+Ctrl+1/Ctrl+End 输入+Ctrl+S 后文件未变）；连续 2 次非 ok 按规则切 Inkscape；0 训练/0 采集；下一步 M346 Inkscape 文档窗渲染标定 |
