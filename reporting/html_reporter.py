"""
HTML 报告生成器 — 单页汇总，展示每条用例的步骤、截图、模板比对结果。
"""

import base64
from pathlib import Path
from datetime import datetime
from typing import List

from core.result_collector import TestResult


def _img_to_base64(path: Path) -> str:
    """将图片文件编码为 base64 内嵌 HTML。"""
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


_STYLE = """
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; background: #f5f5f5; color: #333; }
  .header { background: #2c3e50; color: #fff; padding: 24px 40px; }
  .header h1 { font-size: 22px; }
  .header p { font-size: 13px; opacity: 0.75; margin-top: 4px; }
  .summary { display: flex; gap: 16px; padding: 20px 40px; background: #fff; border-bottom: 1px solid #e0e0e0; }
  .stat { text-align: center; min-width: 70px; }
  .stat .num { font-size: 28px; font-weight: 700; }
  .stat .lbl { font-size: 12px; color: #888; }
  .pass .num { color: #27ae60; } .fail .num { color: #e74c3c; } .skip .num { color: #999; }
  .case { margin: 20px 40px; background: #fff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); overflow: hidden; }
  .case-header { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; cursor: pointer; }
  .case-header:hover { background: #fafafa; }
  .case-title { font-size: 15px; font-weight: 600; }
  .case-meta { font-size: 12px; color: #999; }
  .badge { display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; }
  .badge-pass { background: #d5f5e3; color: #27ae60; } .badge-fail { background: #fadbd8; color: #e74c3c; } .badge-skip { background: #eee; color: #999; }
  .case-body { display: none; border-top: 1px solid #eee; }
  .case.open .case-body { display: block; }
  .step { padding: 10px 20px; border-bottom: 1px solid #f0f0f0; font-size: 13px; }
  .step-time { color: #aaa; font-size: 11px; margin-right: 8px; }
  .img-row { display: flex; gap: 16px; padding: 12px 20px; flex-wrap: wrap; }
  .img-card { border: 1px solid #e8e8e8; border-radius: 6px; overflow: hidden; }
  .img-card img { max-width: 320px; max-height: 200px; display: block; }
  .img-card .caption { font-size: 11px; padding: 4px 8px; background: #fafafa; color: #666; }
  .signal-row { font-family: 'Consolas', monospace; font-size: 11px; padding: 4px 20px; color: #555; white-space: pre-wrap; word-break: break-all; }
  .signal-match { color: #27ae60; } .signal-miss { color: #e74c3c; }
</style>
"""

_SCRIPT = """
<script>
  document.querySelectorAll('.case-header').forEach(h => {
    h.addEventListener('click', () => h.parentElement.classList.toggle('open'));
  });
  // 默认展开第一条
  document.querySelector('.case')?.classList.add('open');
</script>
"""


class HtmlReporter:
    """生成单次执行的 HTML 报告。"""

    def generate(
        self,
        results: List[TestResult],
        vehicle_model: str,
        output_base: Path,
        output_path: Path,
    ) -> Path:
        """
        Args:
            results: 测试结果列表。
            vehicle_model: 车型。
            output_base: 本次执行的根目录。
            output_path: HTML 文件输出路径。
        """
        total = len(results)
        passed = sum(1 for r in results if r.actual_result == "Pass")
        failed = sum(1 for r in results if r.actual_result == "Fail")
        error = sum(1 for r in results if r.actual_result == "Error")
        skipped = sum(1 for r in results if r.actual_result == "Skip")

        html_parts = [
            "<!DOCTYPE html><html><head><meta charset='UTF-8'>",
            f"<title>测试报告 — {vehicle_model} {datetime.now().strftime('%Y-%m-%d %H:%M')}</title>",
            _STYLE,
            "</head><body>",
            # Header
            f"<div class='header'><h1>HMI 测试报告 — {vehicle_model.upper()}</h1>",
            f"<p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p></div>",
            # Summary
            "<div class='summary'>",
            f"<div class='stat'><div class='num'>{total}</div><div class='lbl'>总数</div></div>",
            f"<div class='stat pass'><div class='num'>{passed}</div><div class='lbl'>通过</div></div>",
            f"<div class='stat fail'><div class='num'>{failed + error}</div><div class='lbl'>失败</div></div>",
            f"<div class='stat skip'><div class='num'>{skipped}</div><div class='lbl'>跳过</div></div>",
            "</div>",
        ]

        # Each test case
        for r in results:
            case_dir = output_base / r.test_id
            badge = "badge-pass" if r.actual_result == "Pass" else (
                "badge-fail" if r.actual_result in ("Fail", "Error") else "badge-skip"
            )
            html_parts.append("<div class='case'>")
            html_parts.append(
                f"<div class='case-header'>"
                f"<span class='case-title'>{r.test_id} — {r.test_name}</span>"
                f"<span><span class='case-meta'>{r.duration_seconds:.1f}s &nbsp;</span>"
                f"<span class='badge {badge}'>{r.actual_result}</span></span>"
                f"</div>"
            )
            html_parts.append("<div class='case-body'>")

            # Steps — 每步挂载对应截图
            screenshots_by_index = {}
            for i, sp in enumerate(r.step_screenshots):
                screenshots_by_index[i] = sp

            for i, step_desc in enumerate(r.test_steps):
                html_parts.append(
                    f"<div class='step'>{step_desc}</div>"
                )
                # 该步骤关联的截图
                ss_path = screenshots_by_index.get(i)
                if ss_path:
                    b64 = _img_to_base64(Path(ss_path))
                    if b64:
                        html_parts.append(
                            f"<div class='img-row'>"
                            f"<div class='img-card'>"
                            f"<img src='data:image/png;base64,{b64}'>"
                            f"<div class='caption'>📷 {Path(ss_path).name}</div>"
                            f"</div>"
                            f"</div>"
                        )

            # Template comparison (保留旧逻辑兼容)
            screen_dir = case_dir / "screenshots"
            if screen_dir.exists():
                screens = sorted(screen_dir.glob("*.png"))
                # 过滤掉 step_ 前缀的截图（已在上方步骤中展示）
                other_screens = [s for s in screens if not s.stem.startswith("step_")]
                if other_screens:
                    html_parts.append("<div class='img-row'>")
                    template_map = {
                        "charge_port_opened": "charge_port_car_open.png",
                        "charge_port_closed": "charge_port_car_close.png",
                    }
                    resources_root = Path(__file__).resolve().parent.parent / "resources" / "common"
                    for sp in other_screens:
                        b64_screen = _img_to_base64(sp)
                        stem = sp.stem
                        template_name = template_map.get(stem)
                        if b64_screen:
                            html_parts.append(
                                f"<div class='img-card'>"
                                f"<img src='data:image/png;base64,{b64_screen}'>"
                                f"<div class='caption'>实测截图: {sp.name}</div>"
                                f"</div>"
                            )
                        if template_name:
                            tp = resources_root / template_name
                            b64_tmpl = _img_to_base64(tp)
                            if b64_tmpl:
                                html_parts.append(
                                    f"<div class='img-card'>"
                                    f"<img src='data:image/png;base64,{b64_tmpl}'>"
                                    f"<div class='caption'>模板基准: {template_name}</div>"
                                    f"</div>"
                                )
                    html_parts.append("</div>")

            # Template matches
            if r.template_matches:
                html_parts.append("<div class='step'>📐 模板比对结果:</div>")
                for tm in r.template_matches:
                    score = tm.get("score", 0)
                    passed_tm = tm.get("passed", False)
                    cls = "signal-match" if passed_tm else "signal-miss"
                    html_parts.append(
                        f"<div class='signal-row {cls}'>"
                        f"  模板: {tm.get('template_name', '?')} | "
                        f"方法: {tm.get('method', '?')} | "
                        f"分数: {score:.4f} | "
                        f"{'✓ 通过' if passed_tm else '✗ 失败'}"
                        f"</div>"
                    )

            # Signal / logcat excerpt
            logcat_path = case_dir / "logcat.txt"
            if logcat_path.exists():
                try:
                    with open(logcat_path, "r", encoding="utf-8", errors="replace") as f:
                        log_lines = f.readlines()
                    # 只取包含信号的行
                    signal_lines = [
                        l for l in log_lines
                        if any(kw in l for kw in (
                            "setChargeStatus", "handleUpdateState",
                            "onIntegerChangeSignal", "onFloatChangeSignal",
                            "VESM", "Temperature", "Recv Set",
                        ))
                    ]
                    if signal_lines:
                        html_parts.append("<div class='step'>📡 logcat 信号:</div>")
                        for sl in signal_lines[-20:]:
                            html_parts.append(f"<div class='signal-row'>{sl.strip()}</div>")
                except Exception:
                    pass

            # Video — 使用相对路径，兼容所有浏览器
            video_path = case_dir / "video" / f"{r.test_id}.mp4"
            if video_path.exists():
                # 计算 report.html 到视频文件的相对路径
                import os
                video_url = os.path.relpath(video_path, output_path.parent).replace("\\", "/")
                size_kb = video_path.stat().st_size / 1024
                html_parts.append(
                    f"<div class='step'>🎬 录屏 ({size_kb:.0f} KB) "
                    f"<a href='{video_url}'>📂 用外部播放器打开</a>"
                    f"</div>"
                    f"<div style='padding:0 20px 12px;'>"
                    f"<video width='640' controls>"
                    f"<source src='{video_url}' type='video/mp4'>"
                    f"</video>"
                    f"</div>"
                )

            html_parts.append("</div></div>")  # close case

        html_parts.append(_SCRIPT)
        html_parts.append("</body></html>")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(html_parts))

        return output_path

    def generate_single(self, result: TestResult, step_log_text: str, output_dir: Path) -> Path:
        """生成单用例 HTML 日志（兼容旧接口）。"""
        # Deprecated: use generate() for batch reports
        return output_dir / "log.html"
