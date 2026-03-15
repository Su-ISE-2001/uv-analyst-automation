"""
第六步：等待键盘按下q键
记录操作到GUI数据集
"""
import os
import time
import pyautogui
from pathlib import Path
from core.gui_recorder import GUIRecorder
from core.trajectory_recorder import TrajectoryRecorder
from core.trajectory_helper import save_hotkey_action


def wait_for_key(key: str = 'q', recorder: GUIRecorder = None, trajectory_recorder: TrajectoryRecorder = None):
    """
    等待用户按下指定的键
    
    Args:
        key: 要等待的按键（默认'q'）
        recorder: GUI记录器对象
    """
    print("=" * 60)
    print(f"第六步：等待键盘按下 '{key}' 键")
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
                "key": key,
                "description": f"开始等待按下 '{key}' 键"
            })
        
        print(f"\n等待按下 '{key}' 键...")
        print("(按 Ctrl+C 可以取消等待)")
        print("提示: 如果按键没有反应，请确保以管理员权限运行Python脚本")
        print("     或者在按Q键之前，先点击一下程序窗口以确保焦点在程序上")
        
        start_time = time.time()
        press_time = None
        
        try:
            # 使用 keyboard.wait() 方法，最简单可靠
            # 它会阻塞直到按下指定的键
            print(f"\n请按 '{key}' 键继续...")
            
            # 直接等待目标键被按下（不区分大小写）
            keyboard.wait(key.lower())  # wait() 方法会阻塞直到按下指定键
            press_time = time.time()
            print(f"\n✓ 检测到 '{key}' 键被按下")
                    
        except KeyboardInterrupt:
            print("\n等待被用户中断")
            if recorder:
                recorder.add_custom_action("wait_key_interrupted", {
                    "key": key,
                    "description": "等待按键被用户中断"
                })
            return False
        
        print()  # 换行
        
        # 计算等待时间
        wait_duration = press_time - start_time if press_time else time.time() - start_time
        
        # 保存等待动作的轨迹，描述为“等待换样成功”，记录为wait操作，避免再次等待
        if trajectory_recorder and screenshot_before:
            screenshot_after = trajectory_recorder.get_screenshot()
            trajectory_recorder.save_step(
                action_name="wait",
                action_parameters={"duration": round(wait_duration, 3)},
                element_info=None,
                screenshot_before=screenshot_before,
                screenshot_after=screenshot_after,
                step_instruction="等待换样成功"
            )
        
        # 记录按键事件
        if recorder:
            recorder.add_custom_action("key_press", {
                "key": key,
                "wait_duration_seconds": wait_duration,
                "timestamp": press_time - recorder.start_time if press_time else time.time() - recorder.start_time,
                "description": f"检测到 '{key}' 键被按下"
            })
        
        print(f"✓ 等待完成，共等待 {wait_duration:.2f} 秒")
        print("✓ 第六步完成")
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
    output_file = "step6_wait_keyboard.json"
    recorder = GUIRecorder(output_file)
    
    print("\n" + "=" * 60)
    print("第六步：等待键盘按下 'q' 键（记录操作）")
    print("=" * 60)
    print(f"操作将记录到: {output_file}\n")
    
    # 开始记录（只初始化，不启动实时监听，因为我们手动记录操作）
    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()
    print("✓ 已开始记录操作\n")
    
    try:
        # 执行等待按键操作
        success = wait_for_key(
            key='q',
            recorder=recorder
        )
        
        if success:
            print("\n" + "=" * 60)
            print("第六步完成！已检测到 'q' 键被按下。")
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
                if action_type == 'key_press':
                    key = action.get('data', {}).get('key', '')
                    duration = action.get('data', {}).get('wait_duration_seconds', 0)
                    print(f"  {i}. 按键 '{key}' - 等待时间: {duration:.2f} 秒")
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

