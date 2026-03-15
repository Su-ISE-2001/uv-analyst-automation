"""
第十三步之后：点击导入按钮
记录操作到GUI数据集和轨迹数据集
"""
import time
import random
import pyautogui
from core.gui_recorder import GUIRecorder
from core.trajectory_recorder import TrajectoryRecorder
from core.trajectory_helper import save_click_action


def get_button_rectangle():
    """
    获取导入按钮的矩形区域
    按钮范围: (730,771), (784,770), (731,782), (786,781)

    Returns:
        (x1, y1, x2, y2): 矩形区域坐标
    """
    points = [
        (730, 771),  # 左上
        (784, 770),  # 右上
        (731, 782),  # 左下
        (786, 781),  # 右下
    ]

    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]

    x_min = min(x_coords)
    x_max = max(x_coords)
    y_min = min(y_coords)
    y_max = max(y_coords)

    return (x_min, y_min, x_max, y_max)


def get_random_point_in_rectangle(rect_coords):
    """
    在矩形区域内随机选择一个点

    Args:
        rect_coords: 矩形坐标 (x1, y1, x2, y2)

    Returns:
        (x, y): 随机点的坐标
    """
    x1, y1, x2, y2 = rect_coords

    x_min = min(x1, x2)
    x_max = max(x1, x2)
    y_min = min(y1, y2)
    y_max = max(y1, y2)

    x = random.randint(x_min, x_max)
    y = random.randint(y_min, y_max)

    return (x, y)


def click_import_button(
    button_x: int | None = None,
    button_y: int | None = None,
    button_rect: tuple | None = None,
    recorder: GUIRecorder | None = None,
    trajectory_recorder: TrajectoryRecorder | None = None,
    use_default_rectangle: bool = True,
):
    """
    点击导入按钮
    """
    print("=" * 60)
    print("第十三步之后：点击导入按钮")
    print("=" * 60)

    # 获取按钮坐标或矩形区域
    if use_default_rectangle and button_rect is None and button_x is None:
        button_rect = get_button_rectangle()
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print("\n使用默认导入按钮矩形区域")
        print(f"矩形范围: X[{button_rect[0]}-{button_rect[2]}], Y[{button_rect[1]}-{button_rect[3]}]")
        print(f"在矩形区域内随机选择坐标: ({button_x}, {button_y})")
    elif button_rect is not None:
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print(f"\n在矩形区域内随机选择坐标: ({button_x}, {button_y})")
        print(f"矩形范围: ({button_rect[0]}, {button_rect[1]}) 到 ({button_rect[2]}, {button_rect[3]})")

    print(f"\n点击坐标: ({button_x}, {button_y})")

    try:
        # 移动鼠标到按钮位置
        print(f"\n移动鼠标到导入按钮位置 ({button_x}, {button_y})...")
        pyautogui.moveTo(button_x, button_y, duration=0.5)
        time.sleep(0.3)

        # 记录鼠标移动（GUIRecorder）
        if recorder:
            recorder.add_custom_action(
                "mouse_move",
                {
                    "position": {"x": button_x, "y": button_y},
                    "description": "移动到导入按钮位置",
                },
            )

        # 点击按钮
        print("点击导入按钮...")
        pyautogui.click(button_x, button_y)
        time.sleep(0.5)

        # 保存轨迹（TrajectoryRecorder）
        if trajectory_recorder:
            # 计算bbox
            if button_rect:
                bbox = [button_rect[0], button_rect[1], button_rect[2], button_rect[3]]
            elif use_default_rectangle:
                default_rect = get_button_rectangle()
                bbox = [default_rect[0], default_rect[1], default_rect[2], default_rect[3]]
            else:
                bbox = [button_x - 10, button_y - 10, button_x + 10, button_y + 10]

            save_click_action(
                trajectory_recorder,
                "click",
                button_x,
                button_y,
                bbox,
                step_instruction="点击导入按钮",
            )

        # 记录点击操作（GUIRecorder，向后兼容）
        if recorder:
            click_data = {
                "position": {"x": button_x, "y": button_y},
                "target": "import_button",
                "description": "点击导入按钮",
            }
            if button_rect:
                click_data["rectangle"] = {
                    "points": [
                        (button_rect[0], button_rect[1]),
                        (button_rect[2], button_rect[1]),
                        (button_rect[0], button_rect[3]),
                        (button_rect[2], button_rect[3]),
                    ],
                    "is_random": True,
                }
            elif use_default_rectangle:
                default_rect = get_button_rectangle()
                click_data["rectangle"] = {
                    "points": [
                        (default_rect[0], default_rect[1]),
                        (default_rect[2], default_rect[1]),
                        (default_rect[0], default_rect[3]),
                        (default_rect[2], default_rect[3]),
                    ],
                    "is_random": True,
                }
            recorder.add_custom_action("click", click_data)

        print("✓ 点击导入按钮完成")
        return True

    except Exception as e:
        print(f"点击导入按钮失败: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """单步测试：点击导入按钮"""
    output_file = "step13a_click_import.json"
    recorder = GUIRecorder(output_file)

    print("\n" + "=" * 60)
    print("单步测试：点击导入按钮（记录操作）")
    print("=" * 60)
    print(f"操作将记录到: {output_file}\n")

    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()

    try:
        success = click_import_button(recorder=recorder, use_default_rectangle=True)
        if success:
            print("\n✓ 单步测试完成：导入按钮已点击")
        else:
            print("\n操作失败，请检查错误信息")
    finally:
        recorder.recording = False
        recorder.save_recording()
        print(f"\n✓ 操作已记录到: {output_file}")
        print(f"✓ 共记录 {len(recorder.actions)} 个操作")


if __name__ == "__main__":
    main()


