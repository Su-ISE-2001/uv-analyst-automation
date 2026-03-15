"""
UV Analyst 单软件自动化流程（步骤 1–30.5）
可单独运行、单独发布。
"""
import sys
import time
from datetime import datetime
from pathlib import Path

# 保证项目根在 path 中（便于单独运行或发布为子目录）
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.gui_recorder import GUIRecorder
from core.trajectory_recorder import TrajectoryRecorder
from core.xls_utils import find_latest_xls_file, find_first_prominent_peak, save_result

from uv_analyst.steps.step1_launch_app import launch_by_double_click
from uv_analyst.steps.step2_click_button import wait_and_click_button
from uv_analyst.steps.step3_wait_keyboard import wait_for_key
from uv_analyst.steps.step4_click_button import click_button
from uv_analyst.steps.step5_click_confirm import click_confirm_button
from uv_analyst.steps.step6_wait_keyboard import wait_for_key as wait_for_key_q2
from uv_analyst.steps.step7_click_baseline import click_baseline_button
from uv_analyst.steps.step8_click_instrument import click_instrument_button
from uv_analyst.steps.step9_click_data_mode import click_data_mode_button
from uv_analyst.steps.step10_click_abs import click_abs_option
from uv_analyst.steps.step11_adjust_slit_width import adjust_slit_width
from uv_analyst.steps.step12_select_1_5nm import select_1_5nm
from uv_analyst.steps.step13_double_click_wavelength import double_click_wavelength
from uv_analyst.steps.step13a_click_import import click_import_button
from uv_analyst.steps.step13b_click_select_param_file import click_select_param_file_button
from uv_analyst.steps.step13c_click_open import click_open_button
from uv_analyst.steps.step14_click_confirm import click_confirm_button as click_confirm_step14
from uv_analyst.steps.step15_click_wavelength_scan import click_wavelength_scan_button
from uv_analyst.steps.step16_click_scan import click_scan_button
from uv_analyst.steps.step17_wait_30s import wait_30_seconds
from uv_analyst.steps.step18_click_xls_save import click_xls_save_button
from uv_analyst.steps.step19_input_filename import input_filename
from uv_analyst.steps.step20_click_save import click_save_button as click_save_step20
from uv_analyst.steps.step21_close_xls import close_xls_file
from uv_analyst.steps.step23_click_save import click_save_button as click_save_step23
from uv_analyst.steps.step24_input_filename import input_filename as input_filename_step24
from uv_analyst.steps.step25_click_save import click_save_button as click_save_step25
from uv_analyst.steps.step26_close_application import close_application
from uv_analyst.steps.step27_confirm_exit import confirm_exit
from uv_analyst.steps.step30b_wait_key_q import wait_for_key_q


def run_uv_automation(run_label: str = ""):
    """执行 UV Analyst 完整流程（约 30 步 + 等待 Q）。"""
    run_suffix = f"_{run_label}" if run_label else ""
    output_file = f"uv_automation_{datetime.now().strftime('%Y%m%d_%H%M%S')}{run_suffix}.json"
    recorder = GUIRecorder(output_file)
    recorder.recording = True
    recorder.actions = []
    recorder.start_time = time.time()

    trajectory_recorder = TrajectoryRecorder(
        root_dir="./trajectory_data",
        query=f"UV Analyst自动化{run_suffix}",
        application="UV Analyst for UV2510",
    )

    print("=" * 80)
    print("UV Analyst 自动化（单软件）")
    print("=" * 80)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    print(f"操作记录: {output_file}")
    print(f"轨迹目录: {trajectory_recorder.trajectory_dir}\n")

    step_count = 0
    failed_steps = []

    def step(name, cond, errmsg):
        nonlocal step_count
        step_count += 1
        print(f"\n{'='*80}\n步骤 {step_count}: {name}\n{'='*80}")
        if not cond():
            raise Exception(errmsg)

    try:
        step("双击桌面图标打开软件", lambda: launch_by_double_click(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤1失败")
        time.sleep(2)
        step("等待启动后点击按钮", lambda: wait_and_click_button(auto_detect=True, max_wait_seconds=120, recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤2失败")
        step("等待按键q", lambda: wait_for_key(key='q', recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤3失败")
        step("点击按钮", lambda: click_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤4失败")
        step("点击确定", lambda: click_confirm_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤5失败")
        step("等待按键q", lambda: wait_for_key_q2(key='q', recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤6失败")
        step("点击基线测量", lambda: click_baseline_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤7失败")
        step("点击仪器", lambda: click_instrument_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤8失败")
        step("点击数据方式", lambda: click_data_mode_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤9失败")
        step("点击ABS", lambda: click_abs_option(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤10失败")
        step("调整狭缝宽", lambda: adjust_slit_width(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤11失败")
        step("选择1.5nm", lambda: select_1_5nm(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤12失败")
        step("双击波长输入340", lambda: double_click_wavelength(recorder=recorder, trajectory_recorder=trajectory_recorder, input_value="340"), "步骤13失败")
        step("点击导入", lambda: click_import_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤14失败")
        step("选择参数文件", lambda: click_select_param_file_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤15失败")
        step("点击打开", lambda: click_open_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤16失败")
        step("点击确定并等待", lambda: click_confirm_step14(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤17失败")
        step("点击波长扫描", lambda: click_wavelength_scan_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤18失败")
        step("点击扫描", lambda: click_scan_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤19失败")
        step("等待60秒", lambda: wait_30_seconds(wait_seconds=60, recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤20失败")
        step("点击xls保存", lambda: click_xls_save_button(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤21失败")
        step("输入文件名", lambda: input_filename(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤22失败")
        step("点击保存", lambda: click_save_step20(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤23失败")
        step("关闭xls", lambda: close_xls_file(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤24失败")

        step_count += 1
        print(f"\n{'='*80}\n步骤 {step_count}: 读取xls找第一个明显波峰（数据处理）\n{'='*80}")
        xls_file = find_latest_xls_file(r"E:\code\data")
        if xls_file:
            result = find_first_prominent_peak(xls_file)
            if result:
                result_path = f"step22_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}{run_suffix}.json"
                save_result(result, result_path)
                if "peak_nm" in result:
                    print(f"✓ peak_nm={result['peak_nm']:.6f}, peak_abs={result['peak_abs']:.6f}")
                else:
                    print(f"✓ nm={result['nm']:.6f}, abs={result['abs']:.6f}")
            else:
                print("警告：未找到符合条件的数据")
        else:
            print("警告：未找到xls文件")

        step("点击保存", lambda: click_save_step23(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤26失败")
        step("输入基于时间和nm的文件名", lambda: input_filename_step24(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤27失败")
        step("点击保存", lambda: click_save_step25(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤28失败")
        step("关闭软件", lambda: close_application(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤29失败")
        step("确认退出", lambda: confirm_exit(recorder=recorder, trajectory_recorder=trajectory_recorder, wait_for_dialog=1.0), "步骤30失败")
        print("\n等待软件完全退出...")
        time.sleep(3.0)
        step("等待按键Q（换样）", lambda: wait_for_key_q(recorder=recorder, trajectory_recorder=trajectory_recorder), "步骤30.5失败")

        print(f"\n{'='*80}\n✓ UV Analyst 流程完成（共 {step_count} 步）\n{'='*80}")
    except KeyboardInterrupt:
        print(f"\n用户中断（步骤 {step_count}）")
        failed_steps.append(step_count)
    except Exception as e:
        print(f"\n执行失败（步骤 {step_count}）: {e}")
        failed_steps.append(step_count)
        import traceback
        traceback.print_exc()
    finally:
        recorder.recording = False
        recorder.save_recording()
        trajectory_recorder.save_trajectory()
        total = time.time() - recorder.start_time
        print(f"\n完成步骤: {step_count} | 耗时: {total/60:.2f} 分钟 | 记录: {output_file}")
        if failed_steps:
            print(f"失败步骤: {failed_steps}")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="UV Analyst 单软件自动化")
    p.add_argument("--label", default="", help="运行标签，用于输出文件名")
    p.add_argument("--no-confirm", action="store_true", help="跳过开始确认")
    args = p.parse_args()
    if not args.no_confirm:
        if input("是否开始执行 UV 流程？(y/n): ").strip().lower() != 'y':
            sys.exit(0)
    run_uv_automation(run_label=args.label)
