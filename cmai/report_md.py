"""گزارش فارسی شبیه‌سازی اولیه."""

from cmai.protocol import GATES

LABELS = {
    "activity_r2": "ضریب تعیین فعالیت روی عکس‌های زمانی آزمون",
    "activity_mae": "میانگین خطای مطلق فعالیت",
    "selectivity_r2_meoh": "ضریب تعیین انتخاب‌پذیری متانول",
    "spec_auroc": "AUROC انحراف مشخصات ساخت",
    "spec_recall_at_30": "بازیابی انحراف مشخصات در ۳۰٪ بالای فهرست",
    "deact_auroc": "AUROC غیرفعال‌شدن سریع",
    "rul_spearman": "همبستگی رتبه‌ای عمر باقی‌مانده",
    "optimizer_gain": "بهبود نسبی شاخص هدف روی شارژهای خارج از پنجره",
    "optimizer_in_envelope": "سهم پیشنهادهای داخل پنجرهٔ داخلی",
    "rd_spearman": "همبستگی رتبه‌ای فعالیت آزمایشگاهی",
    "rd_fail_recall_bottom30": "بازیابی فرمولاسیون ضعیف در ۳۰٪ پایین فهرست",
    "regen_agreement": "تطابق اقدام احیا/تعویض با هزینهٔ محقق",
    "monitor_recall": "بازیابی هشدار پایش",
    "monitor_precision": "دقت هشدار پایش",
    "rca_supplier_hit": "بازیابی تأمین‌کنندهٔ S-07 در سه عامل اول افت استحکام",
}


def _fmt(value):
    if isinstance(value, bool):
        return "بله" if value else "خیر"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def render_evidence(reports):
    lines = [
        "# شبیه‌سازی اولیه عملکرد CatalystMind AI",
        "",
        "سامانه هوشمند مدیریت چرخه عمر کاتالیست و بهینه‌سازی عملکرد فرآیندهای صنعتی، برای شرکت توسعه صنایع نفت و گاز سرو.",
        "",
        "این سند نتیجهٔ اجرای پروتکل ثبت‌شده در `cmai/protocol.py` است. کارگاه، محیط مرتبط شبیه‌سازی‌شده است: نه بایگانی تولید سرو، نه نتیجهٔ آزمون تأیید فرمولاسیون، و نه دادهٔ عملیاتی مشتریان.",
        "",
        "نه ماژول نامه روی همین کارگاه به هم وصل‌اند: دوقلوی دیجیتال، پیش‌بینی عملکرد، غیرفعال‌شدن، بهینه‌سازی پنجرهٔ داخلی، اولویت آزمون تحقیق و توسعه، کیفیت ساخت، احیا و جایگزینی، پایش واحد، و شاخص فنی-اقتصادی نسبی.",
        "",
        "پنجرهٔ دما و نسبت خوراک قاعدهٔ داخلی همین نمونه است. تصمیم فرمولاسیون همچنان با کارشناس و آزمون تخصصی است.",
        "",
        "## دانه‌ها",
        "",
    ]
    for report in reports:
        mark = "قبول" if report["passed"] else "رد"
        lines.append(f"- دانه {report['seed']}: {mark}")
    lines.extend(["", "## میانگین شاخص‌ها", ""])
    keys = list(GATES)
    for key in keys:
        values = [report["metrics"][key] for report in reports]
        if isinstance(values[0], bool):
            text = f"{sum(bool(v) for v in values)} از {len(values)}"
        else:
            text = f"{sum(values) / len(values):.3f}"
        lines.append(f"- {LABELS[key]}: {text}")
    lines.extend(["", "## جزئیات دانهٔ نمایش", ""])
    show = reports[0]
    lines.append("| شاخص | مقدار | آستانه | نتیجه |")
    lines.append("| --- | --- | --- | --- |")
    for gate in show["gates"]:
        limit = gate["limit"]
        if gate["mode"] == "ge":
            rule = f"≥ {limit}"
        elif gate["mode"] == "le":
            rule = f"≤ {limit}"
        else:
            rule = "بله"
        result = "قبول" if gate["passed"] else "رد"
        lines.append(f"| {LABELS[gate['key']]} | {_fmt(gate['value'])} | {rule} | {result} |")
    summary = show["summary"]
    lines.extend([
        "",
        "## اندازهٔ کارگاه آزمون",
        "",
        f"بهر آزمون: {summary['batches_test']}، شارژ آزمون: {summary['charges_test']}، "
        f"نرخ انحراف مشخصات: {summary['spec_fail_rate']:.1%}، نرخ افت سریع: {summary['fast_rate']:.1%}، "
        f"شارژ قابل بهینه‌سازی: {summary['eligible_optimizer']}.",
        "",
        "اعتبار مالیاتی موضوع نامه سازوکار تأمین بودجه است و ماژول این نمونه نیست.",
        "",
    ])
    return "\n".join(lines)
