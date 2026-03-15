# UV Analyst 自动化（单软件）

本目录为 **UV Analyst for UV2510** 单软件自动化，可单独运行、单独仓库发布。

## 运行方式

在**项目根目录**下执行：

```bash
python uv_analyst/run_uv_automation.py
```

可选参数：
- `--label <标签>`：输出文件名与轨迹目录会带该标签
- `--no-confirm`：跳过开始确认

## 流程说明

约 30 步 + 等待按键 Q（换样），包括：
- 启动 UV Analyst → 基线/仪器/波长/扫描 → 保存 xls → 处理数据（找第一个明显波峰）→ 保存曲线 → 关闭软件 → 等待按 Q

## 单独发布到 GitHub

若只发布 UV 部分，可复制以下内容到新仓库：

- 本目录 `uv_analyst/`
- 根目录的 `core/`
- 根目录的 `requirements.txt`、`config.yaml`
- 根目录的 `main.py`（可选，用于 record/replay/interactive）

在新仓库中运行方式：

```bash
pip install -r requirements.txt
python uv_analyst/run_uv_automation.py
```

（需保证运行时的当前目录为仓库根目录，或把 `core` 和 `uv_analyst` 放在 `PYTHONPATH` 中。）
