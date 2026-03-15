"""
步骤30.5：等待按键Q按下（等待换样）
记录操作到GUI数据集
"""
import os
import time
import pyautogui
from pathlib import Path
from core.gui_recorder import GUIRecorder
from core.trajectory_recorder import TrajectoryRecorder
from core.trajectory_helper import save_wait_action


def wait_for_key_q(recorder: GUIRecorder = None, trajectory_recorder: TrajectoryRecorder = None):
    """
    等待用户按下Q键（等待换样）
    
    Args:
        recorder: GUI记录器对象
        trajectory_recorder: 轨迹记录器对象
    """
    print("=" * 60)
    print("等待按键Q按下（等待换样）")
    print("=" * 60)
    
    try:
        import keyboard
        
        # 获取等待前的截图
        screenshot_before = None
        if trajectory_recorder:
            screenshot_before = trajectory_recorder.get_screenshot()
        
        # 记录等待开始
        if recorder:
            recorder.add_custom_action("wait_key_start", {
                "key": "q",
                "description": "开始等待按下 'q' 键（等待换样）"
            })
        
        print(f"\n等待按下 'q' 键（等待换样）...")
        print("(按 Ctrl+C 可以取消等待)")
        print("提示: 这是全局键盘监听，无需窗口焦点，在任何位置按Q键都可以")
        print("     如果按键没有反应，请确保以管理员权限运行Python脚本")
        
        start_time = time.time()
        press_time = None
        check_interval = 1.0  # 每秒检查一次
        last_wait_end_time = start_time
        
        print(f"\n请按 'q' 键继续（全局监听，无需窗口焦点）...")
        
        try:
            # 使用循环+轮询方式检测按键，每秒检查一次并记录等待
            while True:
                # 计算本次等待时间（固定1秒）
                wait_duration = check_interval
                
                # 每秒记录一次等待操作到轨迹JSON
                if trajectory_recorder:
                    # 调用save_wait_action，它会自动获取截图、等待、再获取截图并保存
                    save_wait_action(
                        trajectory_recorder,
                        wait_duration,  # 等待时间（1秒）
                        step_instruction="等待换样"
                    )
                else:
                    # 如果没有轨迹记录器，只等待
                    time.sleep(wait_duration)
                
                last_wait_end_time = time.time()
                
                # 检查按键是否被按下（全局监听）
                if keyboard.is_pressed('q'):
                    press_time = time.time()
                    print(f"\n✓ 检测到 'q' 键被按下")
                    break
                
                # 显示等待状态
                elapsed = time.time() - start_time
                print(f"\r已等待 {elapsed:.1f} 秒，等待按 'q' 键...", end="", flush=True)
                    
        except KeyboardInterrupt:
            print("\n等待被用户中断")
            if recorder:
                recorder.add_custom_action("wait_key_interrupted", {
                    "key": "q",
                    "description": "等待按键被用户中断"
                })
            return False
        
        print()  # 换行
        
        # 计算总等待时间
        total_wait_duration = press_time - start_time if press_time else time.time() - start_time
        
        # 如果从上次等待结束到按键按下之间还有剩余时间（小于1秒），记录剩余的等待
        if press_time:
            remaining_after_press = press_time - last_wait_end_time
            if remaining_after_press > 0.01 and trajectory_recorder:
                save_wait_action(
                    trajectory_recorder,
                    remaining_after_press,
                    step_instruction="等待换样"
                )
        
        # 记录按键事件
        if recorder:
            recorder.add_custom_action("wait", {
                "key": "q",
                "wait_duration_seconds": total_wait_duration,
                "timestamp": press_time - recorder.start_time if press_time else time.time() - recorder.start_time,
                "description": "等待换样 - 检测到 'q' 键被按下"
            })
        
        print(f"✓ 等待完成，共等待 {total_wait_duration:.2f} 秒")
        print("✓ 等待换样完成")
        return True
        
    except ImportError:
        print("错误: 需要安装 keyboard 库")
        print("请运行: pip install keyboard")
        return False
    except Exception as e:
        print(f"等待按键失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数 - 等待按下q键并记录操作"""
    # 初始化GUI记录器
    output_file = "step30b_wait_key_q.json"
    recorder = GUIRecorder(output_file)
    
    print("\n" + "=" * 60)
    print("等待按键Q按下（等待换样）（记录操作）")
    print("=" * 60)
    print(f"操作将记录到: {output_file}\n")
    
    # 开始记录（只初始化，不启动实时监听，因为我们手动记录操作）
    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()
    print("✓ 已开始记录操作\n")
    
    try:
        # 执行等待按键操作
        success = wait_for_key_q(
            recorder=recorder
        )
        
        if success:
            print("\n" + "=" * 60)
            print("等待换样完成！已检测到 'q' 键被按下。")
            print("=" * 60)
        else:
            print("\n操作失败或被中断，请检查错误信息")
            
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
                if action_type == 'wait':
                    key = action.get('data', {}).get('key', '')
                    duration = action.get('data', {}).get('wait_duration_seconds', 0)
                    print(f"  {i}. 等待换样 - 按键 '{key}' - 等待时间: {duration:.2f} 秒")
                elif action_type == 'wait_key_start':
                    key = action.get('data', {}).get('key', '')
                    print(f"  {i}. 开始等待按键 '{key}'")
                elif action_type == 'wait_key_interrupted':
                    key = action.get('data', {}).get('key', '')
                    print(f"  {i}. 等待按键 '{key}' 被中断")
                else:
                    print(f"  {i}. {action_type}")


if __name__ == "__main__":
    main()

