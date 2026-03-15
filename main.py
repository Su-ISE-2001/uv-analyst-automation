"""
UV Analyst自动化主程序
提供交互式界面来记录和执行自动化操作
"""
import argparse
import json
import time
from pathlib import Path
from core.uv_analyst_automation import UVAnalystAutomation
from core.gui_recorder import GUIRecorder


def record_mode(shortcut_path: str, output_file: str = "recorded_actions.json"):
    """
    记录模式：记录用户操作并保存为数据集
    
    Args:
        shortcut_path: 软件快捷方式路径
        output_file: 输出文件路径
    """
    print("=" * 60)
    print("GUI操作记录模式")
    print("=" * 60)
    
    automation = UVAnalystAutomation(shortcut_path)
    automation.recorder = GUIRecorder(output_file)
    
    # 启动应用程序
    try:
        automation.launch_application()
        time.sleep(2)
    except Exception as e:
        print(f"启动应用程序失败: {e}")
        return
    
    # 开始记录
    print("\n开始记录操作...")
    print("提示: 现在你可以操作软件，所有操作将被记录")
    print("按 Ctrl+C 或输入 'stop' 停止记录\n")
    
    automation.recorder.start_recording()
    
    try:
        # 等待用户操作
        while True:
            user_input = input("输入 'stop' 停止记录，或按 Ctrl+C: ")
            if user_input.lower() == 'stop':
                break
    except KeyboardInterrupt:
        print("\n收到中断信号...")
    finally:
        automation.recorder.stop_recording()
        automation.recorder.save_recording()
        print(f"\n操作已保存到: {output_file}")
        print(f"共记录 {len(automation.recorder.actions)} 个操作")


def replay_mode(script_file: str, shortcut_path: str = None):
    """
    回放模式：执行已保存的自动化脚本
    
    Args:
        script_file: 脚本文件路径
        shortcut_path: 软件快捷方式路径（如果脚本中没有）
    """
    print("=" * 60)
    print("自动化脚本回放模式")
    print("=" * 60)
    
    # 读取脚本
    if not Path(script_file).exists():
        print(f"错误: 找不到脚本文件 {script_file}")
        return
    
    with open(script_file, 'r', encoding='utf-8') as f:
        script_data = json.load(f)
    
    # 获取快捷方式路径
    if shortcut_path is None:
        shortcut_path = script_data.get('shortcut_path', 
                                        r"C:\Users\Public\Desktop\ UV Analyst for UV2510 4.1.lnk")
    
    automation = UVAnalystAutomation(shortcut_path)
    
    # 启动应用程序
    try:
        automation.launch_application()
        time.sleep(2)
    except Exception as e:
        print(f"启动应用程序失败: {e}")
        return
    
    # 执行脚本
    print(f"\n开始执行脚本: {script_file}")
    print(f"共 {len(script_data.get('actions', []))} 个操作\n")
    
    actions = script_data.get('actions', [])
    for i, action in enumerate(actions, 1):
        action_type = action.get('type')
        print(f"[{i}/{len(actions)}] 执行: {action_type}")
        
        try:
            if action_type == 'click':
                automation.click_button(
                    use_coordinates=(action['x'], action['y']),
                    record=False
                )
            elif action_type == 'input_text':
                automation.input_text(
                    action['text'],
                    use_coordinates=(action.get('x'), action.get('y')),
                    record=False
                )
            elif action_type == 'wait':
                time.sleep(action.get('duration', 1))
            elif action_type == 'screenshot':
                automation.take_screenshot(action.get('filename'))
            elif action_type == 'menu_select':
                automation.select_menu(action['menu_path'], record=False)
            else:
                print(f"未知操作类型: {action_type}")
        except Exception as e:
            print(f"执行操作失败: {e}")
            continue
        
        # 操作间隔
        time.sleep(0.5)
    
    print("\n脚本执行完成!")
    
    # 询问是否关闭应用
    close = input("\n是否关闭应用程序? (y/n): ")
    if close.lower() == 'y':
        automation.close_application()


def interactive_mode(shortcut_path: str):
    """
    交互模式：手动执行自动化操作
    
    Args:
        shortcut_path: 软件快捷方式路径
    """
    print("=" * 60)
    print("交互式自动化模式")
    print("=" * 60)
    
    automation = UVAnalystAutomation(shortcut_path)
    
    # 启动应用程序
    try:
        automation.launch_application()
        time.sleep(2)
    except Exception as e:
        print(f"启动应用程序失败: {e}")
        return
    
    print("\n可用命令:")
    print("  click <x> <y>  - 点击坐标")
    print("  input <x> <y> <text>  - 在坐标输入文本")
    print("  wait <seconds>  - 等待")
    print("  screenshot [filename]  - 截图")
    print("  menu <path>  - 选择菜单（用>分隔）")
    print("  quit  - 退出\n")
    
    while True:
        try:
            command = input("> ").strip().split()
            if not command:
                continue
            
            cmd = command[0].lower()
            
            if cmd == 'quit' or cmd == 'exit':
                break
            elif cmd == 'click' and len(command) >= 3:
                x, y = int(command[1]), int(command[2])
                automation.click_button(use_coordinates=(x, y))
            elif cmd == 'input' and len(command) >= 4:
                x, y = int(command[1]), int(command[2])
                text = ' '.join(command[3:])
                automation.input_text(text, use_coordinates=(x, y))
            elif cmd == 'wait' and len(command) >= 2:
                time.sleep(float(command[1]))
            elif cmd == 'screenshot':
                filename = command[1] if len(command) >= 2 else None
                automation.take_screenshot(filename)
            elif cmd == 'menu' and len(command) >= 2:
                menu_path = command[1].split('>')
                automation.select_menu(menu_path)
            else:
                print("无效命令，请重试")
        except Exception as e:
            print(f"执行命令失败: {e}")
    
    automation.close_application()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="UV Analyst for UV2510 自动化工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 记录模式
  python main.py record -o my_actions.json
  
  # 回放模式
  python main.py replay -s my_actions.json
  
  # 交互模式
  python main.py interactive
        """
    )
    
    parser.add_argument(
        'mode',
        choices=['record', 'replay', 'interactive'],
        help='运行模式: record(记录), replay(回放), interactive(交互)'
    )
    
    parser.add_argument(
        '-p', '--path',
        default=r"C:\Users\Public\Desktop\ UV Analyst for UV2510 4.1.lnk",
        help='软件快捷方式路径'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='recorded_actions.json',
        help='记录模式输出文件路径'
    )
    
    parser.add_argument(
        '-s', '--script',
        help='回放模式脚本文件路径'
    )
    
    args = parser.parse_args()
    
    try:
        if args.mode == 'record':
            record_mode(args.path, args.output)
        elif args.mode == 'replay':
            if not args.script:
                print("错误: 回放模式需要指定脚本文件 (-s)")
                return
            replay_mode(args.script, args.path)
        elif args.mode == 'interactive':
            interactive_mode(args.path)
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

