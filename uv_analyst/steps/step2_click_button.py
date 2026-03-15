"""
第二步：等待2分钟后点击某个按钮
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


def get_button_coordinates():
    """
    获取按钮坐标的辅助函数
    """
    print("\n" + "=" * 60)
    print("获取按钮坐标")
    print("=" * 60)
    print("请将鼠标移动到按钮上，然后按空格键获取坐标")
    print("或者直接输入坐标 (格式: x,y 例如: 100,200)")
    print("或者输入矩形区域 (格式: x1,y1,x2,y2 例如: 10,20,50,60)")
    
    choice = input("\n选择方式 (1=鼠标定位, 2=手动输入坐标, 3=矩形区域): ").strip()
    
    if choice == "1":
        print("\n请将鼠标移动到按钮上，然后按空格键获取坐标...")
        print("(按ESC取消)")
        
        import keyboard
        
        coordinates = None
        cancelled = False
        
        def on_key(event):
            nonlocal coordinates, cancelled
            if event.name == 'space' and event.event_type == 'down':
                x, y = pyautogui.position()
                coordinates = (x, y)
                print(f"\n✓ 获取到坐标: ({x}, {y})")
                keyboard.unhook_all()
            elif event.name == 'esc' and event.event_type == 'down':
                cancelled = True
                print("\n已取消")
                keyboard.unhook_all()
        
        keyboard.on_press(on_key)
        
        try:
            while coordinates is None and not cancelled:
                time.sleep(0.1)
        except KeyboardInterrupt:
            keyboard.unhook_all()
            return None
        
        keyboard.unhook_all()
        
        if cancelled:
            return None
        return coordinates
    elif choice == "2":
        # 手动输入坐标
        coord_input = input("请输入坐标 (x,y): ").strip()
        try:
            x, y = map(int, coord_input.split(','))
            return (x, y)
        except:
            print("坐标格式错误")
            return None
    elif choice == "3":
        # 矩形区域
        rect_input = input("请输入矩形区域 (x1,y1,x2,y2): ").strip()
        try:
            coords = list(map(int, rect_input.split(',')))
            if len(coords) == 4:
                return tuple(coords)  # 返回 (x1, y1, x2, y2)
            else:
                print("矩形格式错误，需要4个坐标")
                return None
        except:
            print("矩形格式错误")
            return None
    else:
        print("无效选择")
        return None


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


def get_button_rectangle():
    """
    获取按钮的矩形区域
    按钮范围: (839,639), (854,637), (836,648), (853,648)
    
    Returns:
        (x1, y1, x2, y2): 矩形区域坐标
    """
    # 定义矩形的四个顶点
    points = [
        (839, 639),  # 左上
        (854, 637),  # 右上
        (836, 648),  # 左下
        (853, 648)   # 右下
    ]
    
    # 计算矩形的边界
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]
    
    x_min = min(x_coords)
    x_max = max(x_coords)
    y_min = min(y_coords)
    y_max = max(y_coords)
    
    return (x_min, y_min, x_max, y_max)


def wait_for_button_ready(button_rect: tuple, max_wait_seconds: int = 120, check_interval: float = 1.0, trajectory_recorder: TrajectoryRecorder = None):
    """
    智能等待按钮出现（通过检测按钮区域的RGB值是否为rgb(240,240,240)）
    每一步等待1秒并写入轨迹JSON文件，描述为"等待软件开启"
    
    Args:
        button_rect: 按钮矩形区域 (x1, y1, x2, y2)
        max_wait_seconds: 最大等待时间（秒），默认120秒
        check_interval: 检查间隔（秒），默认1.0秒
        trajectory_recorder: 轨迹记录器对象，用于记录每次等待操作
    
    Returns:
        bool: 按钮是否已准备好（出现）
    """
    x1, y1, x2, y2 = button_rect
    x_min = min(x1, x2)
    x_max = max(x1, x2)
    y_min = min(y1, y2)
    y_max = max(y1, y2)
    
    # 目标RGB值
    target_rgb = (240, 240, 240)
    # RGB容差（允许一定的误差）
    rgb_tolerance = 5
    
    print(f"\n正在检测按钮是否出现（按钮区域: ({x_min}, {y_min}) 到 ({x_max}, {y_max})）...")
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
                        step_instruction="等待软件开启"
                    )
                else:
                    # 如果没有轨迹记录器，只等待
                    time.sleep(wait_duration)
                
                last_wait_end_time = time.time()
            
            # 获取当前屏幕截图用于RGB检测
            screenshot = pyautogui.screenshot()
            
            # 提取按钮区域
            button_region = screenshot.crop((x_min, y_min, x_max, y_max))
            
            # 计算按钮区域的平均RGB值
            pixels = list(button_region.getdata())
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
                
                # 如果RGB匹配，认为按钮已出现
                if rgb_matched:
                    # 计算从上次等待结束到现在的剩余时间
                    current_time = time.time()
                    remaining_after_detection = current_time - last_wait_end_time
                    
                    # 如果有剩余时间（>0.01秒），记录一个剩余时间的等待动作
                    if remaining_after_detection > 0.01 and trajectory_recorder:
                        save_wait_action(
                            trajectory_recorder,
                            remaining_after_detection,
                            step_instruction="等待软件开启"
                        )
                    
                    total_elapsed = current_time - start_time
                    print(f"\n✓ 检测到按钮已出现（RGB匹配，等待了 {total_elapsed:.1f} 秒，共检测 {check_count} 次）")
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
            step_instruction="等待软件开启"
        )
    
    elapsed = current_time - start_time
    print(f"\n⚠ 等待超时（已等待 {elapsed:.1f} 秒，共检测 {check_count} 次），将尝试点击按钮")
    return False


def wait_and_click_button(wait_minutes: int = None, 
                          button_x: int = None, 
                          button_y: int = None,
                          button_rect: tuple = None,
                          recorder: GUIRecorder = None,
                          trajectory_recorder: TrajectoryRecorder = None,
                          use_default_rectangle: bool = True,
                          auto_detect: bool = True,
                          max_wait_seconds: int = 120):
    """
    智能等待软件启动完成后点击按钮（或固定时间等待）
    
    Args:
        wait_minutes: 等待的分钟数（如果提供，将使用固定等待；否则使用智能检测）
        button_x: 按钮X坐标（如果指定，将使用此坐标）
        button_y: 按钮Y坐标（如果指定，将使用此坐标）
        button_rect: 按钮矩形区域 (x1, y1, x2, y2)，如果提供，将在矩形内随机选择
        recorder: GUI记录器对象
        trajectory_recorder: 轨迹记录器对象
        use_default_rectangle: 是否使用默认矩形区域
        auto_detect: 是否使用智能检测（检测按钮是否出现）
        max_wait_seconds: 智能检测的最大等待时间（秒），默认120秒
    """
    print("=" * 60)
    print("第二步：等待软件启动完成后点击按钮")
    print("=" * 60)
    
    # 获取按钮坐标或矩形区域
    if use_default_rectangle and button_rect is None and button_x is None:
        # 使用默认矩形区域
        button_rect = get_button_rectangle()
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print(f"\n使用默认按钮矩形区域")
        print(f"矩形范围: X[{button_rect[0]}-{button_rect[2]}], Y[{button_rect[1]}-{button_rect[3]}]")
        print(f"在矩形区域内随机选择坐标: ({button_x}, {button_y})")
    elif button_rect is not None:
        # 使用提供的矩形区域
        button_x, button_y = get_random_point_in_rectangle(button_rect)
        print(f"\n在矩形区域内随机选择坐标: ({button_x}, {button_y})")
        print(f"矩形范围: ({button_rect[0]}, {button_rect[1]}) 到 ({button_rect[2]}, {button_rect[3]})")
    elif button_x is None or button_y is None:
        print("\n需要获取按钮的位置...")
        coords = get_button_coordinates()
        if coords is None:
            print("未获取到坐标，操作取消")
            return False
        
        # 判断是单个坐标还是矩形
        if len(coords) == 2:
            button_x, button_y = coords
        elif len(coords) == 4:
            button_rect = coords
            button_x, button_y = get_random_point_in_rectangle(button_rect)
            print(f"\n在矩形区域内随机选择坐标: ({button_x}, {button_y})")
        else:
            print("坐标格式错误")
            return False
    
    print(f"\n点击坐标: ({button_x}, {button_y})")
    
    try:
        # 获取等待前的截图（用于轨迹记录）
        screenshot_before_wait = None
        if trajectory_recorder:
            screenshot_before_wait = trajectory_recorder.get_screenshot()
        
        # 记录等待开始
        wait_start_time = time.time()
        wait_duration = 0
        
        if wait_minutes is not None:
            # 使用固定时间等待（向后兼容）
            if recorder:
                recorder.add_custom_action("wait_start", {
                    "duration_minutes": wait_minutes,
                    "description": f"开始等待 {wait_minutes} 分钟"
                })
            
            wait_seconds = int(wait_minutes * 60)
            print(f"\n等待 {wait_minutes} 分钟 ({wait_seconds} 秒)...")
            print("(可以按 Ctrl+C 提前结束等待)")
            
            # 倒计时显示
            try:
                for remaining in range(wait_seconds, 0, -1):
                    mins, secs = divmod(remaining, 60)
                    time_str = f"{mins:02d}:{secs:02d}"
                    print(f"\r剩余时间: {time_str}", end="", flush=True)
                    time.sleep(1)
                print()  # 换行
            except KeyboardInterrupt:
                print("\n等待被中断")
                if recorder:
                    recorder.add_custom_action("wait_interrupted", {
                        "description": "等待被用户中断"
                    })
                return False
            
            wait_duration = wait_seconds
        elif auto_detect and button_rect is not None:
            # 使用智能检测等待
            if recorder:
                recorder.add_custom_action("wait_start", {
                    "description": "开始智能检测按钮是否出现（检测RGB值）"
                })
            
            # 智能等待按钮出现（检测RGB值，每步等待1秒并写入轨迹JSON）
            button_ready = wait_for_button_ready(
                button_rect, 
                max_wait_seconds=max_wait_seconds,
                check_interval=1.0,  # 每步等待1秒
                trajectory_recorder=trajectory_recorder  # 传递轨迹记录器，用于记录每次等待
            )
            wait_duration = time.time() - wait_start_time
            
            if not button_ready:
                print("⚠ 智能检测超时，但将继续尝试点击按钮")
        else:
            # 如果没有提供等待时间且不使用智能检测，使用默认的短等待
            print("\n等待软件启动（默认等待2秒）...")
            time.sleep(2)
            wait_duration = 2
        
        # 保存等待操作的轨迹
        if trajectory_recorder and screenshot_before_wait:
            screenshot_after_wait = trajectory_recorder.get_screenshot()
            save_wait_action(
                trajectory_recorder,
                wait_duration,
                step_instruction="等待软件启动完成"
            )
        
        # 记录等待结束
        if recorder:
            recorder.add_custom_action("wait_end", {
                "duration_seconds": wait_duration,
                "description": f"等待完成（耗时 {wait_duration:.1f} 秒）"
            })
        
        # 获取点击前的截图
        screenshot_before_click = None
        if trajectory_recorder:
            screenshot_before_click = trajectory_recorder.get_screenshot()
        
        # 移动鼠标到按钮位置
        print(f"\n移动鼠标到按钮位置 ({button_x}, {button_y})...")
        pyautogui.moveTo(button_x, button_y, duration=0.5)
        time.sleep(0.3)
        
        # 记录鼠标移动
        if recorder:
            recorder.add_custom_action("mouse_move", {
                "position": {"x": button_x, "y": button_y},
                "description": "移动到按钮位置"
            })
        
        # 点击按钮
        print("点击按钮...")
        pyautogui.click(button_x, button_y)
        time.sleep(0.5)
        
        # 获取点击后的截图
        screenshot_after_click = None
        if trajectory_recorder:
            screenshot_after_click = trajectory_recorder.get_screenshot()
        
        # 保存点击操作的轨迹
        if trajectory_recorder and screenshot_before_click:
            # 计算bbox
            if button_rect:
                bbox = [button_rect[0], button_rect[1], button_rect[2], button_rect[3]]
            elif use_default_rectangle:
                default_rect = get_button_rectangle()
                bbox = [default_rect[0], default_rect[1], default_rect[2], default_rect[3]]
            else:
                # 使用点击位置作为bbox中心，创建一个小的bbox
                bbox = [button_x - 10, button_y - 10, button_x + 10, button_y + 10]
            
            save_click_action(
                trajectory_recorder,
                "click",
                button_x,
                button_y,
                bbox,
                step_instruction="点击按钮"
            )
        
        # 记录点击操作（用于向后兼容的recorder）
        if recorder:
            click_data = {
                "position": {"x": button_x, "y": button_y},
                "target": "button",
                "description": "点击按钮"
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
        print("✓ 第二步完成")
        return True
        
    except Exception as e:
        print(f"点击按钮失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数 - 等待2分钟后点击按钮并记录操作"""
    # 初始化GUI记录器
    output_file = "step2_click_button.json"
    recorder = GUIRecorder(output_file)
    
    print("\n" + "=" * 60)
    print("第二步：等待2分钟后点击按钮（记录操作）")
    print("=" * 60)
    print(f"操作将记录到: {output_file}\n")
    
    # 开始记录（只初始化，不启动实时监听，因为我们手动记录操作）
    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()
    print("✓ 已开始记录操作\n")
    
    try:
        # 执行等待和点击操作（使用默认按钮矩形区域）
        success = wait_and_click_button(
            wait_minutes=2,
            recorder=recorder,
            use_default_rectangle=True  # 使用默认矩形区域
        )
        
        if success:
            print("\n" + "=" * 60)
            print("第二步完成！按钮应该已经被点击。")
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
                    print(f"  {i}. 点击按钮 - 坐标: ({pos.get('x')}, {pos.get('y')})")
                elif action_type == 'wait_start':
                    duration = action.get('data', {}).get('duration_minutes', 0)
                    print(f"  {i}. 开始等待 - {duration} 分钟")
                elif action_type == 'wait_end':
                    duration = action.get('data', {}).get('duration_minutes', 0)
                    print(f"  {i}. 等待完成 - {duration} 分钟")
                elif action_type == 'mouse_move':
                    pos = action.get('data', {}).get('position', {})
                    print(f"  {i}. 鼠标移动 - 坐标: ({pos.get('x')}, {pos.get('y')})")
                else:
                    print(f"  {i}. {action_type}")


if __name__ == "__main__":
    main()

