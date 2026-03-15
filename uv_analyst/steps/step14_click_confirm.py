"""
第十四步：点击确定按钮
记录操作到GUI数据集
"""
import os
import time
import random
import pyautogui
from pathlib import Path
from core.gui_recorder import GUIRecorder
from core.trajectory_recorder import TrajectoryRecorder
from core.trajectory_helper import save_click_action, save_wait_action


def get_button_rectangle():
    """
    获取确定按钮的矩形区域
    按钮范围: (1017,760), (1093,760), (1018,778), (1092,776)
    
    Returns:
        (x1, y1, x2, y2): 矩形区域坐标
    """
    # 定义矩形的四个顶点
    points = [
        (1017, 760),  # 左上
        (1093, 760),  # 右上
        (1018, 778),  # 左下
        (1092, 776)   # 右下
    ]
    
    # 计算矩形的边界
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
    
    # 确保x1 < x2, y1 < y2
    x_min = min(x1, x2)
    x_max = max(x1, x2)
    y_min = min(y1, y2)
    y_max = max(y1, y2)
    
    # 在矩形内随机选择一个点
    x = random.randint(x_min, x_max)
    y = random.randint(y_min, y_max)
    
    return (x, y)


def get_detection_rectangle():
    """
    获取检测区域的矩形
    检测区域: (18,831), (68,834), (22,875), (64,875)
    
    Returns:
        (x1, y1, x2, y2): 矩形区域坐标
    """
    # 定义矩形的四个顶点
    points = [
        (18, 831),   # 左上
        (68, 834),   # 右上
        (22, 875),   # 左下
        (64, 875)    # 右下
    ]
    
    # 计算矩形的边界
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]
    
    x_min = min(x_coords)
    x_max = max(x_coords)
    y_min = min(y_coords)
    y_max = max(y_coords)
    
    return (x_min, y_min, x_max, y_max)


def wait_for_detection_ready(detection_rect: tuple, max_wait_seconds: int = 120, check_interval: float = 1.0, trajectory_recorder: TrajectoryRecorder = None):
    """
    智能等待检测区域变成目标RGB值（通过检测区域的RGB值是否为rgb(95,111,146)）
    每一步等待1秒并写入轨迹JSON文件，描述为"等待设置完成"
    检测结果不保存进json文件，只保存等待操作
    
    Args:
        detection_rect: 检测矩形区域 (x1, y1, x2, y2)
        max_wait_seconds: 最大等待时间（秒），默认120秒
        check_interval: 检查间隔（秒），默认1.0秒
        trajectory_recorder: 轨迹记录器对象，用于记录每次等待操作
    
    Returns:
        bool: 检测区域是否已变成目标RGB值
    """
    x1, y1, x2, y2 = detection_rect
    x_min = min(x1, x2)
    x_max = max(x1, x2)
    y_min = min(y1, y2)
    y_max = max(y1, y2)
    
    # 目标RGB值
    target_rgb = (95, 111, 146)
    # RGB容差（允许一定的误差）
    rgb_tolerance = 5
    
    print(f"\n正在检测区域是否变成目标RGB（检测区域: ({x_min}, {y_min}) 到 ({x_max}, {y_max})）...")
    print(f"目标RGB: rgb{target_rgb}")
    print(f"最大等待时间: {max_wait_seconds} 秒")
    print(f"检测间隔: {check_interval} 秒")
    
    start_time = time.time()
    check_count = 0
    last_wait_end_time = start_time  # 记录上次等待结束的时间
    
    while time.time() - start_time < max_wait_seconds:
        try:
            check_count += 1
            elapsed = time.time() - start_time
            remaining_time = max_wait_seconds - elapsed
            
            # 计算本次等待时间：如果剩余时间>=1秒，等待1秒；否则等待剩余时间
            wait_duration = min(check_interval, remaining_time)
            
            # 如果等待时间>0.01秒，才进行等待并记录
            if wait_duration > 0.01:
                # 每次等待并记录等待操作到轨迹JSON
                if trajectory_recorder:
                    # 调用save_wait_action，它会自动获取截图、等待、再获取截图并保存
                    save_wait_action(
                        trajectory_recorder,
                        wait_duration,  # 等待时间（1秒或剩余时间）
                        step_instruction="等待设置完成"
                    )
                else:
                    # 如果没有轨迹记录器，只等待
                    time.sleep(wait_duration)
                
                last_wait_end_time = time.time()
            
            # 获取当前屏幕截图用于RGB检测
            screenshot = pyautogui.screenshot()
            
            # 提取检测区域
            detection_region = screenshot.crop((x_min, y_min, x_max, y_max))
            
            # 计算检测区域的平均RGB值
            pixels = list(detection_region.getdata())
            if pixels:
                # 计算平均RGB
                total_r, total_g, total_b = 0, 0, 0
                for pixel in pixels:
                    if len(pixel) == 3:  # RGB
                        r, g, b = pixel
                    elif len(pixel) == 4:  # RGBA
                        r, g, b, _ = pixel
                    else:
                        continue
                    total_r += r
                    total_g += g
                    total_b += b
                
                pixel_count = len(pixels)
                avg_r = total_r // pixel_count
                avg_g = total_g // pixel_count
                avg_b = total_b // pixel_count
                avg_rgb = (avg_r, avg_g, avg_b)
                
                # 检查RGB是否匹配（允许容差）
                r_match = abs(avg_r - target_rgb[0]) <= rgb_tolerance
                g_match = abs(avg_g - target_rgb[1]) <= rgb_tolerance
                b_match = abs(avg_b - target_rgb[2]) <= rgb_tolerance
                rgb_matched = r_match and g_match and b_match
                
                # 显示检测信息
                status = "✓ 匹配" if rgb_matched else "✗ 不匹配"
                print(f"\r检测 #{check_count} | 已等待 {elapsed:.1f}秒 | 平均RGB: rgb{avg_rgb} | {status}", end="", flush=True)
                
                # 如果RGB匹配，认为检测区域已变成目标RGB值
                if rgb_matched:
                    # 计算从上次等待结束到现在的剩余时间
                    current_time = time.time()
                    remaining_after_detection = current_time - last_wait_end_time
                    
                    # 如果有剩余时间（>0.01秒），记录一个剩余时间的等待动作
                    if remaining_after_detection > 0.01 and trajectory_recorder:
                        save_wait_action(
                            trajectory_recorder,
                            remaining_after_detection,
                            step_instruction="等待设置完成"
                        )
                    
                    total_elapsed = current_time - start_time
                    print(f"\n✓ 检测到区域已变成目标RGB（等待了 {total_elapsed:.1f} 秒，共检测 {check_count} 次）")
                    return True
            
            # 如果剩余时间不足，退出循环
            if remaining_time <= 0.01:
                break
            
        except Exception as e:
            print(f"\n检测过程中出错: {e}")
            time.sleep(check_interval)
            continue
    
    # 超时：计算从上次等待结束到现在的剩余时间
    current_time = time.time()
    remaining_after_timeout = current_time - last_wait_end_time
    
    # 如果有剩余时间（>0.01秒），记录一个剩余时间的等待动作
    if remaining_after_timeout > 0.01 and trajectory_recorder:
        save_wait_action(
            trajectory_recorder,
            remaining_after_timeout,
            step_instruction="等待设置完成"
        )
    
    elapsed = current_time - start_time
    print(f"\n⚠ 等待超时（已等待 {elapsed:.1f} 秒，共检测 {check_count} 次），将继续执行")
    return False


def click_confirm_button(button_x: int = None, 
                         button_y: int = None,
                         button_rect: tuple = None,
                         recorder: GUIRecorder = None,
                         trajectory_recorder: TrajectoryRecorder = None,
                         use_default_rectangle: bool = True):
    """
    点击确定按钮
    
    Args:
        button_x: 按钮X坐标（如果指定，将使用此坐标）
        button_y: 按钮Y坐标（如果指定，将使用此坐标）
        button_rect: 按钮矩形区域 (x1, y1, x2, y2)，如果提供，将在矩形内随机选择
        recorder: GUI记录器对象
        use_default_rectangle: 是否使用默认矩形区域
    """
    print("=" * 60)
    print("第十四步：点击确定按钮")
    print("=" * 60)
    
    # 获取按钮坐标或矩形区域
    if use_default_rectangle and button_rect is None and button_x is None:
        # 使用默认矩形区域
        button_rect = get_button_rectangle()
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print(f"\n使用默认确定按钮矩形区域")
        print(f"矩形范围: X[{button_rect[0]}-{button_rect[2]}], Y[{button_rect[1]}-{button_rect[3]}]")
        print(f"在矩形区域内随机选择坐标: ({button_x}, {button_y})")
    elif button_rect is not None:
        # 使用提供的矩形区域
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print(f"\n在矩形区域内随机选择坐标: ({button_x}, {button_y})")
        print(f"矩形范围: ({button_rect[0]}, {button_rect[1]}) 到 ({button_rect[2]}, {button_rect[3]})")
    
    print(f"\n点击坐标: ({button_x}, {button_y})")
    
    try:
        # 获取点击前的截图
        screenshot_before_click = None
        if trajectory_recorder:
            screenshot_before_click = trajectory_recorder.get_screenshot()
        
        # 移动鼠标到按钮位置
        print(f"\n移动鼠标到确定按钮位置 ({button_x}, {button_y})...")
        pyautogui.moveTo(button_x, button_y, duration=0.5)
        time.sleep(0.3)
        
        # 记录鼠标移动
        if recorder:
            recorder.add_custom_action("mouse_move", {
                "position": {"x": button_x, "y": button_y},
                "description": "移动到确定按钮位置"
            })
        
        # 点击按钮
        print("点击确定按钮...")
        pyautogui.click(button_x, button_y)
        time.sleep(0.5)
        
        # 获取点击后的截图并保存轨迹
        if trajectory_recorder and screenshot_before_click:
            screenshot_after_click = trajectory_recorder.get_screenshot()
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
                step_instruction="点击确定按钮"
            )
        
        # 记录点击操作（向后兼容）
        if recorder:
            click_data = {
                "position": {"x": button_x, "y": button_y},
                "target": "confirm_button",
                "description": "点击确定按钮"
            }
            if button_rect:
                click_data["rectangle"] = {
                    "points": [
                        (button_rect[0], button_rect[1]),
                        (button_rect[2], button_rect[1]),
                        (button_rect[0], button_rect[3]),
                        (button_rect[2], button_rect[3])
                    ],
                    "is_random": True
                }
            else:
                # 即使没有显式提供button_rect，如果使用了默认矩形，也记录
                if use_default_rectangle:
                    default_rect = get_button_rectangle()
                    click_data["rectangle"] = {
                        "points": [
                            (default_rect[0], default_rect[1]),
                            (default_rect[2], default_rect[1]),
                            (default_rect[0], default_rect[3]),
                            (default_rect[2], default_rect[3])
                        ],
                        "is_random": True
                    }
            recorder.add_custom_action("click", click_data)
        
        print("✓ 点击操作完成")
        
        # 智能等待：检测指定区域是否变成目标RGB值
        detection_rect = get_detection_rectangle()
        max_wait_seconds = 120
        
        # 记录等待开始
        wait_start_time = time.time()
        if recorder:
            recorder.add_custom_action("wait_start", {
                "description": "开始智能检测区域RGB值变化"
            })
        
        # 智能等待检测区域变成目标RGB值
        detection_ready = wait_for_detection_ready(
            detection_rect,
            max_wait_seconds=max_wait_seconds,
            check_interval=1.0,  # 每步等待1秒
            trajectory_recorder=trajectory_recorder
        )
        
        wait_duration = time.time() - wait_start_time
        
        # 记录等待结束
        if recorder:
            recorder.add_custom_action("wait_end", {
                "duration_seconds": wait_duration,
                "description": f"等待完成（耗时 {wait_duration:.1f} 秒）"
            })
        
        if detection_ready:
            print("✓ 检测完成，区域已变成目标RGB值")
        else:
            print("⚠ 检测超时，但将继续执行")
        
        print("✓ 第十四步完成")
        return True
        
    except Exception as e:
        print(f"点击确定按钮失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数 - 点击确定按钮并记录操作"""
    # 初始化GUI记录器
    output_file = "step14_click_confirm.json"
    recorder = GUIRecorder(output_file)
    
    print("\n" + "=" * 60)
    print("第十四步：点击确定按钮并等待15秒（记录操作）")
    print("=" * 60)
    print(f"操作将记录到: {output_file}\n")
    
    # 开始记录（只初始化，不启动实时监听，因为我们手动记录操作）
    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()
    print("✓ 已开始记录操作\n")
    
    try:
        # 执行点击操作（使用默认确定按钮矩形区域）
        success = click_confirm_button(
            recorder=recorder,
            use_default_rectangle=True  # 使用默认矩形区域
        )
        
        if success:
            print("\n" + "=" * 60)
            print("第十四步完成！确定按钮应该已经被点击，并已等待15秒。")
            print("=" * 60)
        else:
            print("\n操作失败，请检查错误信息")
            
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 停止记录并保存
        recorder.recording = False
        recorder.save_recording()
        
        print(f"\n✓ 操作已记录到: {output_file}")
        print(f"✓ 共记录 {len(recorder.actions)} 个操作")
        
        # 显示记录的操作摘要
        if recorder.actions:
            print("\n操作摘要:")
            for i, action in enumerate(recorder.actions, 1):
                action_type = action.get('type', 'unknown')
                if action_type == 'click':
                    pos = action.get('data', {}).get('position', {})
                    print(f"  {i}. 点击确定按钮 - 坐标: ({pos.get('x')}, {pos.get('y')})")
                elif action_type == 'wait_start':
                    duration = action.get('data', {}).get('duration_seconds', 0)
                    print(f"  {i}. 开始等待 - {duration} 秒")
                elif action_type == 'wait_end':
                    duration = action.get('data', {}).get('duration_seconds', 0)
                    print(f"  {i}. 等待完成 - {duration} 秒")
                elif action_type == 'wait_interrupted':
                    print(f"  {i}. 等待被中断")
                elif action_type == 'mouse_move':
                    pos = action.get('data', {}).get('position', {})
                    print(f"  {i}. 鼠标移动 - 坐标: ({pos.get('x')}, {pos.get('y')})")
                else:
                    print(f"  {i}. {action_type}")


if __name__ == "__main__":
    main()

