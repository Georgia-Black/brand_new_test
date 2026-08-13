"""
CLI 入口 — 命令行参数解析与测试执行。

Usage:
    # 执行某车型全部启用用例
    python -m runner.cli --vehicle sha_erev

    # 执行指定用例
    python -m runner.cli --vehicle sha_erev --test-id AVP_TC001_0001

    # 执行并发送邮件
    python -m runner.cli --vehicle sha_erev --email

    # 列表所有可用车型
    python -m runner.cli --list-vehicles

    # 查看某车型启用的用例
    python -m runner.cli --vehicle sha_erev --list-tests
"""

import argparse
import sys
from pathlib import Path

# 将项目根目录加入 sys.path，确保各模块可导入
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


def main():
    # Windows 终端默认 GBK 编码，无法输出 ✓、📊 等字符，统一改为 UTF-8
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="hmi-test",
        description="车载 HMI UI 自动化测试框架",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m runner.cli --vehicle sha_erev
  python -m runner.cli --vehicle sha_erev --test-id AVP_TC001_0001
  python -m runner.cli --vehicle sha_erev --email
  python -m runner.cli --list-vehicles
        """,
    )

    parser.add_argument(
        "--vehicle", "-v",
        type=str,
        help="车型 code（如 sha_erev）",
    )
    parser.add_argument(
        "--test-id", "-t",
        nargs="*",
        help="限定执行的用例 ID（白名单，支持多个）",
    )
    parser.add_argument(
        "--device", "-d",
        type=str,
        help="ADB 设备序列号（可选，覆盖 vehicles.yaml 配置）",
    )
    parser.add_argument(
        "--slice",
        action="store_true",
        help="开启视频切片（默认关闭，节省存储空间）",
    )
    parser.add_argument(
        "--email",
        action="store_true",
        help="执行后发送邮件报告",
    )
    parser.add_argument(
        "--tag",
        type=str,
        default="",
        help="本次执行的标签，会追加到输出目录名中（如 --tag stars → 145118-stars）",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="启动 HTTP 服务器托管报告，自动打开浏览器（视频和超链接可用）",
    )
    parser.add_argument(
        "--list-vehicles",
        action="store_true",
        help="列出所有已注册车型",
    )
    parser.add_argument(
        "--list-tests",
        action="store_true",
        help="列出指定车型的启用用例",
    )

    args = parser.parse_args()

    # --list-vehicles
    if args.list_vehicles:
        from core.config_loader import ConfigLoader
        cfg = ConfigLoader()
        models = cfg.get_all_vehicle_models()
        print("已注册车型:")
        for m in models:
            v = cfg.get_vehicle(m)
            print(f"  {m:20s} — {v.get('name', '')}")
        return

    # --vehicle 是必须的（除非仅 list）
    if not args.vehicle:
        if args.list_tests:
            parser.error("--list-tests 需要指定 --vehicle")
        else:
            parser.print_help()
            return

    # --list-tests
    if args.list_tests:
        from core.config_loader import ConfigLoader
        from runner.test_loader import TestLoader
        cfg = ConfigLoader()
        vehicle_cfg = cfg.get_vehicle(args.vehicle)
        driver_file = vehicle_cfg.get("driver_file", f"{args.vehicle}.json")
        driver_path = cfg.get_project_root() / "drivers" / driver_file
        loader = TestLoader(str(driver_path))
        print(f"车型: {args.vehicle}  ({vehicle_cfg.get('name', '')})")
        print(f"启用用例 ({loader.total_enabled}):")
        for tid in sorted(loader.enabled_ids):
            print(f"  [✓] {tid}")
        print(f"跳过用例 ({len(loader.get_disabled_ids())}):")
        for tid in sorted(loader.get_disabled_ids()):
            print(f"  [ ] {tid}")
        return

    # --- 执行 ---
    from runner.test_executor import TestExecutor

    executor = TestExecutor(
        vehicle_model=args.vehicle,
        device_serial=args.device,
    )
    summary = executor.run(
        test_ids=args.test_id,
        tag=args.tag,
        send_email=args.email,
        slice_enabled=args.slice,
        serve=args.serve,
    )

    # 返回非零 exit code 如果有失败
    if summary.get("failed", 0) > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
