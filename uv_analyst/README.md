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
