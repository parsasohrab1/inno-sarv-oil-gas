"""رابط HTTP کنسول CatalystMind."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import hmac
import os
import secrets
import time

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from cmai.benchmark import router as benchmark_router
from cmai.domain import ACTION_FA, FAMILIES, FAIL_FA, MODULES, PLANTS, off_window
from cmai.engine import rationale, recommend, root_causes, scenario
from cmai.pipeline import prepare
from cmai.protocol import GATES
from cmai.public_datasets import list_datasets, refresh_datasets

STATE = {}
TOKENS = {}
USERS = {
    "researcher": "کارشناس تحقیق و توسعه",
    "quality": "کارشناس کنترل کیفیت تولید",
    "engineer": "مهندس فرایند",
    "analyst": "کارشناس فنی و اقتصادی",
}
TOKEN_TTL_SECONDS = max(300, int(os.getenv("CMAI_SESSION_TTL_SECONDS", "28800")))


class LoginBody(BaseModel):
    username: str
    password: str


class ScenarioBody(BaseModel):
    charge_id: str
    temperature: float
    pressure: float
    ratio: float
    poison: float = 0.2
    metals: float = 0.2
    tos: float = 120


class OptimizeBody(BaseModel):
    charge_id: str


def _auth(authorization: str = Header(default="")):
    token = authorization.removeprefix("Bearer ").strip()
    session = TOKENS.get(token)
    if not session or session["expires_at"] <= time.time():
        TOKENS.pop(token, None)
        raise HTTPException(status_code=401, detail="auth")
    return session["user"]


def _charge(charge_id):
    for row in STATE["charges"]:
        if row["id"] == charge_id:
            return row
    raise HTTPException(status_code=404, detail="charge")


@asynccontextmanager
async def lifespan(_app):
    payload = prepare()
    STATE["model"] = payload["model"]
    STATE["batches"] = payload["batches"]
    STATE["charges"] = payload["charges"]
    STATE["report"] = payload["report"]
    STATE["loaded_at"] = datetime.now(timezone.utc).isoformat()
    yield


app = FastAPI(title="CatalystMind AI", lifespan=lifespan)
app.include_router(benchmark_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CMAI_CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:4173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"ok": True, "product": "CatalystMind AI"}


@app.post("/api/login")
def login(body: LoginBody):
    role = USERS.get(body.username)
    if role is None:
        raise HTTPException(status_code=401, detail="auth")
    password = os.getenv(f"CMAI_PASSWORD_{body.username.upper()}", "")
    if not password:
        raise HTTPException(status_code=503, detail="account_not_configured")
    if not hmac.compare_digest(body.password, password):
        raise HTTPException(status_code=401, detail="auth")
    token = secrets.token_urlsafe(32)
    TOKENS[token] = {
        "user": {"username": body.username, "role": role},
        "expires_at": time.time() + TOKEN_TTL_SECONDS,
    }
    return {
        "token": token,
        "username": body.username,
        "role": role,
        "expires_in": TOKEN_TTL_SECONDS,
    }


@app.post("/api/logout")
def logout(authorization: str = Header(default=""), _user=Depends(_auth)):
    token = authorization.removeprefix("Bearer ").strip()
    TOKENS.pop(token, None)
    return {"ok": True}


@app.get("/api/overview")
def overview(_user=Depends(_auth)):
    report = STATE["report"]
    batches = [row for row in STATE["batches"] if row["test"]]
    charges = [row for row in STATE["charges"] if row["test"]]
    return {
        "company": "شرکت توسعه صنایع نفت و گاز سرو",
        "product": "سامانه هوشمند مدیریت چرخه عمر کاتالیست و بهینه‌سازی عملکرد فرآیندهای صنعتی",
        "short": "CatalystMind AI",
        "modules": MODULES,
        "summary": report["summary"],
        "metrics": report["metrics"],
        "passed": report["passed"],
        "gates_passed": sum(1 for gate in report["gates"] if gate["passed"]),
        "gates_total": len(report["gates"]),
        "economics": report["economics"],
        "kpis": {
            "batches": len(batches),
            "charges": len(charges),
            "spec_fail": sum(1 for row in batches if row["spec_fail"]),
            "fast": sum(1 for row in charges if row["fast"]),
            "alerts": sum(1 for row in charges if row["p_fast"] >= 0.5),
        },
    }


@app.get("/api/catalog")
def catalog(_user=Depends(_auth)):
    families = []
    for key, spec in FAMILIES.items():
        t_nom, p_nom, ratio_nom = spec["t_nom"], spec["p_nom"], spec["ratio_nom"]
        families.append({
            "id": key,
            "fa": spec["fa"],
            "domain": spec["domain"],
            "metal_name": spec["metal_name"],
            "ratio_fa": spec["ratio_fa"],
            "t_nom": t_nom,
            "p_nom": p_nom,
            "ratio_nom": ratio_nom,
            "t_min": round(t_nom * 0.97, 1),
            "t_max": round(t_nom * 1.04, 1),
            "p_min": round(p_nom * 0.95, 2),
            "p_max": round(p_nom * 1.06, 2),
            "ratio_min": round(ratio_nom * 0.98, 3),
            "ratio_max": round(ratio_nom * 1.20, 3),
        })
    return {
        "families": families,
        "plants": [{"id": item[0], "fa": item[1], "family": item[2]} for item in PLANTS],
        "actions": ACTION_FA,
        "fails": FAIL_FA,
        "modules": MODULES,
    }


def _match(row, q):
    if not q:
        return True
    blob = " ".join(str(row.get(key, "")) for key in ("id", "family", "plant_id", "plant_fa", "supplier", "batch_id"))
    return q.strip() in blob


@app.get("/api/batches")
def batches(q: str = "", scope: str = "test", spec: str = "all", _user=Depends(_auth)):
    rows = []
    for row in STATE["batches"]:
        if scope == "test" and not row["test"]:
            continue
        if spec == "fail" and not row["spec_fail"]:
            continue
        if spec == "pass" and row["spec_fail"]:
            continue
        if not _match(row, q):
            continue
        rows.append(row)
    rows.sort(key=lambda item: -item["p_spec"])
    return {"rows": rows[:240]}


@app.get("/api/charges")
def charges(q: str = "", scope: str = "test", family: str = "", _user=Depends(_auth)):
    rows = []
    for row in STATE["charges"]:
        if scope == "test" and not row["test"]:
            continue
        if family and row["family"] != family:
            continue
        if not _match(row, q):
            continue
        item = dict(row)
        item["off_window"] = bool(off_window(row["t_rel"], row["ratio_rel"]))
        rows.append(item)
    rows.sort(key=lambda item: item["pred_rul"])
    return {"rows": rows[:300]}


@app.post("/api/twin")
def twin(body: ScenarioBody, _user=Depends(_auth)):
    charge = _charge(body.charge_id)
    return scenario(
        STATE["model"],
        charge,
        body.temperature,
        body.pressure,
        body.ratio,
        body.poison,
        body.metals,
        body.tos,
    )


@app.post("/api/optimize")
def optimize(body: OptimizeBody, _user=Depends(_auth)):
    charge = _charge(body.charge_id)
    advice = recommend(STATE["model"], charge)
    advice["notes"] = rationale(charge, advice)
    advice["family"] = charge["family"]
    advice["ratio_fa"] = FAMILIES[charge["family"]]["ratio_fa"]
    advice["current_temperature"] = charge["temperature"]
    advice["current_pressure"] = charge["pressure"]
    advice["current_ratio"] = charge["ratio"]
    advice["current_off_window"] = bool(off_window(charge["t_rel"], charge["ratio_rel"]))
    return advice


@app.get("/api/rca")
def rca(event: str = "crush", _user=Depends(_auth)):
    return {"event": event, "rows": root_causes(STATE["batches"], STATE["charges"], event)}


@app.get("/api/plants")
def plants(_user=Depends(_auth)):
    return {"rows": STATE["report"]["plants"]}


@app.get("/api/economics")
def economics_view(_user=Depends(_auth)):
    return STATE["report"]["economics"]


@app.get("/api/evidence")
def evidence(_user=Depends(_auth)):
    return {
        "report": STATE["report"],
        "labels": {
            "activity_r2": "ضریب تعیین فعالیت",
            "activity_mae": "خطای مطلق فعالیت",
            "selectivity_r2_meoh": "ضریب تعیین انتخاب‌پذیری متانول",
            "spec_auroc": "AUROC کیفیت ساخت",
            "spec_recall_at_30": "بازیابی انحراف در ۳۰٪ بالا",
            "deact_auroc": "AUROC غیرفعال‌شدن",
            "rul_spearman": "همبستگی عمر باقی‌مانده",
            "optimizer_gain": "بهبود نسبی بهینه‌ساز",
            "optimizer_in_envelope": "پیشنهاد داخل پنجره",
            "rd_spearman": "همبستگی رتبه‌ای تحقیق و توسعه",
            "rd_fail_recall_bottom30": "بازیابی فرمولاسیون ضعیف",
            "regen_agreement": "تطابق تصمیم احیا",
            "monitor_recall": "بازیابی هشدار پایش",
            "monitor_precision": "دقت هشدار پایش",
            "rca_supplier_hit": "شناسایی تأمین‌کننده S-07",
        },
        "gates_meta": {key: {"mode": mode, "limit": limit} for key, (mode, limit) in GATES.items()},
    }


@app.get("/api/live-status")
def live_status(_user=Depends(_auth)):
    checked_at = datetime.now(timezone.utc).isoformat()
    modules = [{
        "id": item["id"],
        "title": item["title"],
        "source_label": "کارگاه شبیه‌سازی؛ بدون اتصال به سرو",
        "connection_status": "not_connected",
        "data_status": "simulated",
    } for item in MODULES]
    return {
        "checked_at": checked_at,
        "data_generated_at": STATE.get("loaded_at"),
        "connection_status": "not_connected",
        "data_status": "simulated",
        "modules": modules,
    }



@app.get("/api/datasets")
def public_datasets(_user=Depends(_auth)):
    return list_datasets()


@app.post("/api/datasets/refresh")
def refresh_public_datasets(_user=Depends(_auth)):
    return refresh_datasets()


@app.get("/api/research-models")
def research_models(_user=Depends(_auth)):
    report_path = Path(__file__).resolve().parents[1] / "reports" / "benzene_cyclohexene_model_evaluation.json"
    if not report_path.exists():
        return {
            "status": "not_trained",
            "scope": "benzene-to-cyclohexene selective hydrogenation only",
            "message": "مدل پژوهشی هنوز اجرا و اعتبارسنجی نشده است.",
        }
    return json.loads(report_path.read_text(encoding="utf-8"))


@app.get("/api/research-models/eth")
def eth_research_models(_user=Depends(_auth)):
    report_path = Path(__file__).resolve().parents[1] / "reports" / "eth_higher_alcohol_model_evaluation.json"
    if not report_path.exists():
        return {
            "status": "not_trained",
            "scope": "higher-alcohol synthesis only",
            "message": "مدل پژوهشی ETH هنوز اجرا و اعتبارسنجی نشده است.",
        }
    return json.loads(report_path.read_text(encoding="utf-8"))
