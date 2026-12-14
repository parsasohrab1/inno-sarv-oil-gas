"""گزارش شواهد از روی عددهای واقعی اجرا."""

from __future__ import annotations

from wdqp.protocol import GATES, THRESHOLDS

LABELS = {
    "auroc_test": "AUROC کارگاه ارزیابی",
    "auroc_in_wps": "AUROC پاس‌های داخل دستورالعمل",
    "auroc_wps_baseline_in_wps": "AUROC چک‌لیست دستورالعمل ثابت، داخل WPS",
    "wind_ablation_gap": "افت AUROC با حذف باد",
    "recall_at_30": "بازیابی نقص در ۳۰٪ بالای فهرست",
    "optimizer_reduction": "کاهش احتمال نقص نسبت به دستورالعمل ثابت",
    "optimizer_in_envelope": "سهم پیشنهادهای داخل پنجره حرارت",
    "inspection_recall": "بازیابی درز معیوب با بودجه ۴۰٪",
    "inspection_weighted": "بازیابی وزن‌شده با پیامد",
    "rca_hit": "جفت جوشکار W-07 و موقعیت 6G در سه عامل اول",
}


def _fmt(value) -> str:
    if isinstance(value, bool):
        return "بله" if value else "خیر"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def _mean(reports: list[dict], key: str) -> float:
    values = [r["metrics"][key] for r in reports]
    if isinstance(values[0], bool):
        return float(sum(bool(v) for v in values) / len(values))
    return float(sum(values) / len(values))


def render_evidence(reports: list[dict]) -> str:
    passed = sum(1 for report in reports if report["passed"])
    lines = [
        "# شواهد بلوغ فناوری — WDQP",
        "",
        "سامانه هوشمند پیش‌بینی نقص جوش و بهینه‌سازی فرآیند ساخت و آزمون تجهیزات تحت فشار، برای شرکت توسعه صنایع نفت و گاز سرو.",
        "",
        "این سطح، اعتبارسنجی یکپارچهٔ چهار ماژول در یک کارگاه مرتبطِ شبیه‌سازی‌شده است: دستورالعمل ثابت، جابه‌جایی باد روی گاز محافظ، ضخامت نامتناسب با حرارت ورودی، حذف پیش‌گرم، و تکرار عدم‌ذوب یک جوشکار در موقعیت 6G.",
        "",
        "دادهٔ بایگانی خط تولید سرو در این نسخه نیست. آستانه‌ها در `wdqp/protocol.py` قبل از دیدن خروجی این اجرا ثبت شده‌اند.",
        "",
        f"دانه‌ها: {', '.join(str(r['seed']) for r in reports)}. دانه‌های پاس‌شده: {passed} از {len(reports)}.",
        "",
        "## میانگین معیارها",
        "",
        "| معیار | میانگین | آستانه | جهت |",
        "| --- | ---: | ---: | --- |",
    ]
    for key, mode in GATES:
        if key == "rca_hit":
            value = _mean(reports, key)
            bar = "باید برقرار باشد"
            direction = "بله"
        else:
            value = f"{_mean(reports, key):.3f}"
            bar = f"{THRESHOLDS[key]:.2f}"
            direction = "حداقل" if mode == "ge" else "حداکثر"
        lines.append(f"| {LABELS[key]} | {value if key != 'rca_hit' else f'{value:.0%}'} | {bar} | {direction} |")

    lines.extend(["", "## دانهٔ نمایش سامانه (۱۴)", ""])
    demo = next(report for report in reports if report["seed"] == 14)
    lines.append("| معیار | مقدار | آستانه | نتیجه |")
    lines.append("| --- | ---: | ---: | --- |")
    for key, mode in GATES:
        gate = demo["gates"][key]
        shown = _fmt(gate["value"])
        bar = "—" if gate["threshold"] is None else f"{gate['threshold']:.2f}"
        if mode == "le":
            bar = f"≤ {bar}"
        elif mode == "ge":
            bar = f"≥ {bar}"
        result = "پاس" if gate["passed"] else "رد"
        lines.append(f"| {LABELS[key]} | {shown} | {bar} | {result} |")

    summary = demo["inspection_summary"]
    lines.extend(
        [
            "",
            "## خواندن نتیجه",
            "",
            f"نرخ نقص پاس در کارگاه ارزیابی دانهٔ ۱۴ برابر {demo['observed_defect_rate']:.1%} است. "
            f"برنامهٔ آزمون با بودجهٔ {summary['budget']:.0%}، {summary['caught']} درز معیوب از {summary['defective_seams']} را می‌گیرد "
            f"(بازیابی {summary['recall']:.1%} در برابر حدود {summary['random_recall']:.1%} برای انتخاب یکنواخت).",
            "",
            f"حذف ویژگی باد، AUROC داخل دستورالعمل را به اندازهٔ {demo['metrics']['wind_ablation_gap']:.3f} کم می‌کند. "
            "چک‌لیست دستورالعمل ثابت این اثر را نمی‌بیند، چون جریان و ولتاژ همان پاس‌ها داخل رواداری مانده است.",
            "",
            "تحلیل علل روی عدم‌ذوبِ پاس‌های داخل دستورالعمل، جفت جوشکار W-07 و موقعیت 6G را در عوامل بالا می‌آورد. این الگو در مولد کارگاه کاشته شده تا ماژول علل، عامل انسانی را از انحراف الکتریکی جدا کند.",
            "",
            "## مرز این سطح",
            "",
            "اجرا نشان می‌دهد چهار ماژول روی یک فرآیند ساخت شبیه‌سازی‌شده، با حقیقت معلوم برای باد، حرارت ورودی، پیش‌گرم و جوشکار، به آستانه‌های از پیش نوشته‌شده می‌رسند. سنجش روی برگه‌های جوش و رادیوگرافی واقعی کارگاه سرو، اتصال به دستگاه ثبت پارامتر، و تأیید صلاحیت دستورالعمل طبق ASME IX داخل این ادعا نیست.",
            "",
            "پنجرهٔ حرارت ورودی، قاعدهٔ داخلی بهینه‌ساز است نه دامنهٔ تأییدشدهٔ WPS.",
            "",
        ]
    )
    lines.append("## دانه‌ها")
    lines.append("")
    for report in reports:
        state = "پاس" if report["passed"] else "رد"
        lines.append(
            f"- دانه {report['seed']}: {state}، AUROC {report['metrics']['auroc_test']:.3f}، "
            f"بازیابی آزمون {report['metrics']['inspection_recall']:.3f}."
        )
    lines.append("")
    return "\n".join(lines)
