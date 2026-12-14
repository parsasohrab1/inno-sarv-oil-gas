"""رابط HTTP سامانه WDQP."""

from __future__ import annotations

from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from wdqp.domain import (
    BAND_FA,
    DEFECT_TYPES,
    JOINTS,
    MATERIAL_NAMES,
    MATERIALS,
    POSITIONS,
    PROCESS_FA,
    PROCESSES,
    TYPE_FA,
)
from wdqp.engine import group_seams, inspection_plan, local_drivers, nominal_case_prediction, rationale, recommend_case, root_causes, what_if
from wdqp.pipeline import prepare

STATE: dict = {}
security = HTTPBearer(auto_error=False)

USERS = {
    "inspector": {"password": "sarv-qc", "role": "بازرس کنترل کیفیت"},
    "manager": {"password": "sarv-prod", "role": "مدیر تولید"},
    "engineer": {"password": "sarv-weld", "role": "مهندس جوش"},
}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    records, model, report = prepare(seed=14, use_cache=True)
    STATE["records"] = records
    STATE["model"] = model
    STATE["report"] = report
    STATE["tokens"] = {}
    yield


app = FastAPI(title="WDQP", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoginBody(BaseModel):
    username: str
    password: str


class WhatIfBody(BaseModel):
    seam_id: str
    current: float | None = None
    voltage: float | None = None
    speed: float | None = None
    preheat: float | None = None
    humidity: float | None = None
    wind: float | None = None
    low_hydrogen: bool | None = None
    pwht: bool | None = None


class OptimizeBody(BaseModel):
    material: str
    thickness: float = Field(gt=4, lt=80)
    process: str
    position: str = "1G"
    joint: str = "V-groove"
    humidity: float = 48
    wind: float = 0.6
    welder_id: str | None = None


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> dict:
    if credentials is None or credentials.credentials not in STATE.get("tokens", {}):
        raise HTTPException(status_code=401, detail="ورود لازم است")
    return STATE["tokens"][credentials.credentials]


def _bars(dist: dict) -> list[dict]:
    items = [{"key": key, "label": TYPE_FA[key], "p": float(dist.get(key, 0.0))} for key in DEFECT_TYPES]
    items.sort(key=lambda item: item["p"], reverse=True)
    return items


def _seam_card(seam: dict) -> dict:
    top = seam["top"]
    return {
        "seam_id": seam["seam_id"],
        "equipment_tag": top["equipment_tag"],
        "equipment_title": top["equipment_title"],
        "service": top["service"],
        "process": top["process"],
        "process_fa": PROCESS_FA.get(top["process"], top["process"]),
        "material": top["material"],
        "material_fa": MATERIALS[top["material"]]["fa"],
        "thickness": top["thickness"],
        "position": top["position"],
        "joint": top["joint"],
        "welder_id": top["welder_id"],
        "campaign": top["campaign"],
        "p_defect": seam["p_defect"],
        "band": seam["band"],
        "band_fa": BAND_FA[seam["band"]],
        "seam_defect": seam["seam_defect"],
        "defect_types": seam["defect_types"],
        "defect_types_fa": [TYPE_FA.get(name, name) for name in seam["defect_types"]],
        "in_wps": seam["in_wps"],
        "lethal": bool(top["lethal"]),
        "design_pressure": top["design_pressure"],
        "consequence": seam["consequence"],
    }


def _test_records() -> list[dict]:
    return [row for row in STATE["records"] if row["is_test"]]


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "ready": "records" in STATE, "product": "WDQP"}


@app.post("/api/login")
def login(body: LoginBody) -> dict:
    user = USERS.get(body.username)
    if user is None or user["password"] != body.password:
        raise HTTPException(status_code=401, detail="نام کاربری یا گذرواژه نادرست است")
    token = uuid4().hex
    STATE["tokens"][token] = {"username": body.username, "role": user["role"]}
    return {"token": token, "role": user["role"], "username": body.username}


@app.get("/api/overview")
def overview(_user: dict = Depends(current_user)) -> dict:
    report = STATE["report"]
    seams = group_seams(_test_records())
    bands = {name: 0 for name in ("low", "watch", "high", "critical")}
    for seam in seams:
        bands[seam["band"]] += 1
    ranked = sorted(seams, key=lambda item: item["p_defect"], reverse=True)
    metrics = report["metrics"]
    return {
        "company": "شرکت توسعه صنایع نفت و گاز سرو",
        "vendor": "پتروپالاتوس",
        "product": "WDQP",
        "headline": "پیش‌بینی نقص جوش پیش از آزمون غیرمخرب",
        "notice": "احتمال‌ها قبل از آزمون محاسبه شده‌اند. نتیجهٔ آزمون فقط برای سنجش پیش‌بینی و تحلیل علل نشان داده می‌شود. داده، کارگاه مرتبط شبیه‌سازی‌شده است نه بایگانی تولید سرو.",
        "modules": [
            {"id": "predict", "title": "پیش‌بینی احتمال نقص", "text": "با پارامتر پاس، جنس، ضخامت، جوشکار و شرایط محیط، احتمال نقص هر درز قبل از آزمون برآورد می‌شود."},
            {"id": "optimize", "title": "بهینه‌سازی پارامتر", "text": "برای هر ترکیب جنس و ضخامت، پنجرهٔ کم‌ریسک‌تر از دستورالعمل ثابت پیشنهاد می‌شود."},
            {"id": "rca", "title": "علل ریشه‌ای تکرار", "text": "نقص‌های تکراری به جوشکار، موقعیت، باد، رطوبت یا حرارت ورودی نسبت داده می‌شود."},
            {"id": "ndt", "title": "اولویت آزمون", "text": "بودجهٔ محدود آزمون روی درزهای پرریسک و پرمخاطره متمرکز می‌شود."},
        ],
        "kpis": {
            "test_seams": report["test_seams"],
            "test_passes": report["test_passes"],
            "observed_defect_rate": report["observed_defect_rate"],
            "auroc": metrics["auroc_test"],
            "auroc_in_wps": metrics["auroc_in_wps"],
            "inspection_recall": metrics["inspection_recall"],
            "inspection_random": metrics["inspection_random"],
            "optimizer_reduction": metrics["optimizer_reduction"],
            "critical_seams": bands["critical"] + bands["high"],
        },
        "bands": bands,
        "confusion": report["confusion"],
        "passed": report["passed"],
        "top_seams": [_seam_card(seam) for seam in ranked[:8]],
    }


@app.get("/api/catalog")
def catalog(_user: dict = Depends(current_user)) -> dict:
    welders = []
    seen = set()
    for row in STATE["records"]:
        if row["welder_id"] in seen:
            continue
        seen.add(row["welder_id"])
        welders.append({"id": row["welder_id"], "skill": row["welder_skill"]})
    welders.sort(key=lambda item: item["id"])
    return {
        "materials": [{"id": name, "fa": MATERIALS[name]["fa"]} for name in MATERIAL_NAMES],
        "processes": [{"id": name, "fa": PROCESS_FA[name]} for name in PROCESSES],
        "positions": list(POSITIONS),
        "joints": list(JOINTS),
        "welders": welders,
        "defect_types": [{"id": key, "fa": TYPE_FA[key]} for key in DEFECT_TYPES],
    }


@app.get("/api/seams")
def seams(
    band: str | None = None,
    q: str | None = None,
    scope: str = Query(default="test"),
    _user: dict = Depends(current_user),
) -> dict:
    source = _test_records() if scope != "all" else STATE["records"]
    cards = [_seam_card(seam) for seam in group_seams(source)]
    if band:
        cards = [card for card in cards if card["band"] == band]
    if q:
        needle = q.strip().lower()
        cards = [
            card
            for card in cards
            if needle in card["seam_id"].lower()
            or needle in card["equipment_tag"].lower()
            or needle in card["welder_id"].lower()
            or needle in card["material"].lower()
        ]
    cards.sort(key=lambda card: card["p_defect"], reverse=True)
    return {"items": cards}


@app.get("/api/seams/{seam_id}")
def seam_detail(seam_id: str, _user: dict = Depends(current_user)) -> dict:
    passes = [row for row in STATE["records"] if row["seam_id"] == seam_id]
    if not passes:
        raise HTTPException(status_code=404, detail="درز پیدا نشد")
    grouped = group_seams(passes)[0]
    top = grouped["top"]
    drivers = local_drivers(STATE["model"], top)
    pass_rows = []
    for row in sorted(passes, key=lambda item: item["pass_id"]):
        pass_rows.append(
            {
                "pass_id": row["pass_id"],
                "current": row["current"],
                "voltage": row["voltage"],
                "speed": row["speed"],
                "heat_input": row["heat_input"],
                "preheat": row["preheat"],
                "humidity": row["humidity"],
                "wind": row["wind"],
                "low_hydrogen": row["low_hydrogen"],
                "pwht": row["pwht"],
                "in_wps": row["in_wps"],
                "p_defect": row["p_defect"],
                "band": row["band"],
                "band_fa": BAND_FA[row["band"]],
                "defect": row["defect"],
                "defect_type": row["defect_type"],
                "defect_type_fa": TYPE_FA.get(row["defect_type"], row["defect_type"]),
                "bars": _bars(row["probs"]),
            }
        )
    return {
        "card": _seam_card(grouped),
        "drivers": drivers,
        "passes": pass_rows,
        "bars": _bars(top["probs"]),
    }


@app.post("/api/what-if")
def what_if_endpoint(body: WhatIfBody, _user: dict = Depends(current_user)) -> dict:
    passes = [row for row in STATE["records"] if row["seam_id"] == body.seam_id]
    if not passes:
        raise HTTPException(status_code=404, detail="درز پیدا نشد")
    base = max(passes, key=lambda row: row["p_defect"])
    overrides = body.model_dump(exclude={"seam_id"})
    result = what_if(STATE["model"], base, overrides)
    result["bars"] = _bars(result.pop("probs"))
    result["base_p"] = base["p_defect"]
    return result


@app.post("/api/optimize")
def optimize(body: OptimizeBody, _user: dict = Depends(current_user)) -> dict:
    if body.material not in MATERIALS or body.process not in PROCESSES:
        raise HTTPException(status_code=422, detail="جنس یا فرآیند ناشناخته است")
    case = body.model_dump()
    if body.welder_id:
        history = [row for row in STATE["records"] if row["welder_id"] == body.welder_id]
        if history:
            case["welder_skill"] = history[-1]["welder_skill"]
            case["prior_defect_rate"] = history[-1]["prior_defect_rate"]
    nominal = nominal_case_prediction(STATE["model"], case)
    best = recommend_case(STATE["model"], case)
    return {
        "nominal": {**nominal, "bars": _bars(nominal.pop("probs"))},
        "best": {**best, "bars": _bars(best.pop("probs"))},
        "rationale": rationale(nominal, best, case),
        "material_fa": MATERIALS[body.material]["fa"],
        "process_fa": PROCESS_FA[body.process],
    }


@app.get("/api/rca")
def rca(
    defect_type: str = "lack_of_fusion",
    in_wps_only: bool = True,
    _user: dict = Depends(current_user),
) -> dict:
    if defect_type not in DEFECT_TYPES:
        raise HTTPException(status_code=422, detail="نوع نقص ناشناخته است")
    items = root_causes(STATE["records"], defect_type, in_wps_only=in_wps_only)
    return {
        "defect_type": defect_type,
        "defect_type_fa": TYPE_FA[defect_type],
        "in_wps_only": in_wps_only,
        "items": items,
    }


@app.get("/api/inspection")
def inspection(budget: float = Query(default=0.40, gt=0.05, lt=0.95), _user: dict = Depends(current_user)) -> dict:
    plan = inspection_plan(STATE["records"], budget)
    for item in plan["items"]:
        item["band_fa"] = BAND_FA[item["band"]]
        item["defect_types_fa"] = [TYPE_FA.get(name, name) for name in item["defect_types"]]
        item["process_fa"] = PROCESS_FA.get(item["process"], item["process"])
    return plan


@app.get("/api/welders")
def welders(_user: dict = Depends(current_user)) -> dict:
    grouped: dict[str, list] = {}
    for row in STATE["records"]:
        grouped.setdefault(row["welder_id"], []).append(row)
    items = []
    for welder_id, rows in grouped.items():
        test_rows = [row for row in rows if row["is_test"]] or rows
        items.append(
            {
                "id": welder_id,
                "skill": rows[0]["welder_skill"],
                "passes": len(rows),
                "defect_rate": sum(1 for row in rows if row["defect"]) / len(rows),
                "test_p": sum(row["p_defect"] for row in test_rows) / len(test_rows),
                "position_6g": sum(1 for row in rows if row["position"] == "6G"),
            }
        )
    items.sort(key=lambda item: item["defect_rate"], reverse=True)
    return {"items": items}


@app.get("/api/evidence")
def evidence(_user: dict = Depends(current_user)) -> dict:
    report = STATE["report"]
    return {
        "seed": report.get("seed", 14),
        "passed": report["passed"],
        "gates": report["gates"],
        "metrics": report["metrics"],
        "inspection": report["inspection_summary"],
        "rca_top": report["rca_top_detail"],
        "optimizer_examples": report["optimizer_examples"],
        "boundary": "اعتبارسنجی در کارگاه مرتبط شبیه‌سازی‌شده است. برگه جوش و فیلم رادیوگرافی واقعی سرو به این نسخه وصل نشده است.",
    }
