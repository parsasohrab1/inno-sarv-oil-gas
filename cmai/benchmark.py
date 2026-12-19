"""Public-source capability benchmark for CatalystMind AI."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/api/benchmark")
def benchmark():
    vendors = [
        {"name": "Clariant CLARITY Prime", "performance": "documented", "live_data": "documented", "digital_twin": "partial", "rnd": "not_publicly_established", "qc": "not_publicly_established", "lifecycle": "documented", "source": "https://www.clariant.com/en/Corporate/News/2024/03/Clariant-launches-CLARITY-Prime"},
        {"name": "Topsoe Connected Services / ClearView", "performance": "documented", "live_data": "documented", "digital_twin": "partial", "rnd": "partial", "qc": "not_publicly_established", "lifecycle": "documented", "source": "https://www.topsoe.com/solutions/services/connected-services"},
        {"name": "AspenTech Aspen OnLine", "performance": "documented", "live_data": "documented", "digital_twin": "documented", "rnd": "not_publicly_established", "qc": "not_publicly_established", "lifecycle": "partial", "source": "https://aspentech.com/en/products/pages/aspen-online"},
        {"name": "KBC Petro-SIM Reactor Suite", "performance": "documented", "live_data": "partial", "digital_twin": "documented", "rnd": "partial", "qc": "not_publicly_established", "lifecycle": "partial", "source": "https://www.kbc.global/process-optimization/technology/simulation-software/petro-sim-reactor-suite/"},
        {"name": "Honeywell UOP / Plant Cognition", "performance": "documented", "live_data": "partial", "digital_twin": "documented", "rnd": "partial", "qc": "documented", "lifecycle": "documented", "source": "https://www.honeywell.com/us/en/solutions/catalysts"},
        {"name": "CatalystMind AI (current prototype)", "performance": "simulation_only", "live_data": "not_connected", "digital_twin": "simulation_only", "rnd": "simulation_only", "qc": "simulation_only", "lifecycle": "simulation_only", "source": "https://github.com/parsasohrab1/inno-sarv-oil-gas"},
    ]
    return {
        "legend": {"documented": "در مستندات عمومی تأیید شده", "partial": "قابلیت مرتبط / جزئی", "not_publicly_established": "در منبع عمومی بررسی‌شده احراز نشد", "simulation_only": "فقط شبیه‌سازی نمونه فعلی", "not_connected": "اتصال برقرار نیست"},
        "vendors": vendors,
        "disclaimer": "این ارزیابی رومیزی بر پایه صفحات عمومی فروشندگان است؛ آزمون عملی، امتیازدهی کمی یا مقایسه دقت مدل‌ها انجام نشده است. عدم احراز عمومی به معنی نبود قابلیت نیست."
    }
