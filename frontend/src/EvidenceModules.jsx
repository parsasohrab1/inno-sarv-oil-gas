import evidence from "./moduleEvidence.json";

const fa = (value, digits = 0) => value === null || value === undefined || value === "" ? "—" : Number.isFinite(Number(value)) ? new Intl.NumberFormat("fa-IR", { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(Number(value)) : String(value);
const pct = (value, digits = 1) => value === null || value === undefined ? "—" : `${fa(Number(value) * 100, digits)}٪`;
const metric = (value, digits = 3) => value === null || value === undefined ? "—" : fa(value, digits);
const MODEL_FA = {
  performance: "پیش‌بینی عملکرد متانول",
  quality: "پیش‌بینی ویژگی کیفیت BET",
  rnd: "رتبه‌بندی پژوهش و توسعه",
  optimization: "بهینه‌سازی آفلاین",
  digital_twin: "دوقلوی دیجیتال راکتور DME/متانول",
  deactivation: "تحلیل غیرفعال‌شدن",
  plant_monitoring: "پایش فرایند TEP",
  regeneration: "شواهد احیای کاتالیست",
  economics: "مدل فنی‌اقتصادی",
};
const MODULE_FA = {twin:"دوقلوی دیجیتال",performance:"عملکرد",deactivation:"غیرفعال‌شدن",optimize:"بهینه‌سازی",rnd:"تحقیق و توسعه",quality:"کیفیت",regen:"احیا",plants:"پایش واحد",economics:"اقتصادی"};
const DATA_STATUS_FA = {
  downloaded_and_mapped: "دریافت و جانمایی شده",
  downloaded_local_research_copy_license_unverified: "نسخه محلی؛ مجوز بازتوزیع احراز نشده",
  downloaded_local_license_unverified: "نسخه محلی؛ مجوز بازتوزیع احراز نشده",
  curated_literature_evidence: "شواهد ادبیات ساختاریافته",
  local_only_not_redistributable: "فقط محلی؛ بازتوزیع مجاز نیست",
  metadata_downloaded_raw_files_blocked: "فراداده موجود؛ فایل خام مسدود",
  bibliographic_metadata_downloaded_dataset_not_found: "فراداده مقاله موجود؛ فایل دیتاست یافت نشده",
};
const BENCH_FA = {
  documented: "مستند در منبع عمومی",
  partial: "جزئی / مرتبط",
  not_publicly_established: "در منبع بررسی‌شده احراز نشد",
  simulation_only: "فقط نمونه شبیه‌سازی",
  not_connected: "متصل نیست",
};
function Pill({ children, kind = "neutral" }) { return <span className={`pill ${kind}`}>{children}</span>; }
function Kpi({ label, value, note }) { return <div className="card"><div className="label">{label}</div><strong>{value}</strong>{note ? <small>{note}</small> : null}</div>; }
function SectionNote({ children }) { return <div className="notice">{children}</div>; }
function Table({ headers, children }) { return <div className="scroll"><table><thead><tr>{headers.map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{children}</tbody></table></div>; }

export function RegenerationEvidence() {
  const d = evidence.regeneration;
  return <div className="stack">
    <SectionNote>داده این بخش از ۶ شاهد ادبیات علمی درباره چند خانواده متفاوت کاتالیست استخراج شده است؛ این موارد معادل سابقه احیای کاتالیست سرو نیستند و برای آموزش یک مدل عمومی احیا کافی نیستند.</SectionNote>
    <div className="grid kpis"><Kpi label="شواهد مستند" value={fa(d.source_count)} /><Kpi label="موارد دارای بازیابی عددی" value={fa(d.records.filter(x => x.recovery_min_pct !== null).length)} /><Kpi label="مدل ML احیا" value="آموزش داده نشده" /></div>
    <Table headers={["کاتالیست", "تاریخچه / کاربرد", "روش احیا", "بازیابی گزارش‌شده", "شناسه مقاله"]}>
      {d.records.map(r => <tr key={r.id}><td>{r.catalyst}</td><td>{r.history}</td><td>{r.treatment}</td><td>{r.recovery_min_pct === null ? "گزارش کیفی؛ بدون درصد قابل استخراج" : r.recovery_min_pct === r.recovery_max_pct ? `${fa(r.recovery_min_pct)}٪` : `${fa(r.recovery_min_pct)} تا ${fa(r.recovery_max_pct)}٪`}</td><td><a href={`https://doi.org/${r.doi}`} target="_blank" rel="noreferrer">{r.doi}</a></td></tr>)}
    </Table>
    <SectionNote>برای تکمیل مدل احیا باید داده جفت‌شده کاتالیست تازه / مصرف‌شده / احیاشده، شرایط احیا، هزینه، افت فعالیت و عمر پس از احیا برای کاتالیست هدف سرو دریافت شود.</SectionNote>
  </div>;
}

export function CustomerMonitoringEvidence() {
  const d = evidence.plants;
  const t = d.tep || {};
  return <div className="stack">
    <SectionNote>هیچ اتصال زنده یا فایل Historian/SCADA از واحد مشتری سرو ثبت نشده است. داده‌های زیر دو مرجع پژوهشی آزمایشگاهی و یک بنچمارک شبیه‌سازی فرایند هستند؛ آن‌ها را نباید وضعیت واحد سرو تلقی کرد.</SectionNote>
    <div className="grid kpis"><Kpi label="سری‌های Pd/CeO₂" value={fa(d.pd_tos_summary.length)} note="داده آزمایشگاهی زمان روی جریان"/><Kpi label="کاتالیست‌های Ni" value={fa(d.ni_tos_summary.length)} note="داده آزمایشگاهی متاناسیون"/><Kpi label="داده TEP" value={fa(t.rows)} note="زیرمجموعه شبیه‌سازی؛ نه داده سرو"/><Kpi label="اتصال واحد سرو" value="برقرار نیست" /></div>
    <h3>روندهای آزمایشگاهی Ni-methanation</h3>
    <Table headers={["کاتالیست", "نقاط", "تبدیل ابتدا", "تبدیل انتها", "انتخاب‌پذیری انتها", "افق آزمون (ساعت)"]}>
      {d.ni_tos_summary.map(r => <tr key={r.catalyst}><td>{r.catalyst}</td><td>{fa(r.points)}</td><td>{pct(r.conversion_start)}</td><td>{pct(r.conversion_end)}</td><td>{pct(r.selectivity_end)}</td><td>{fa(r.tos_end, 1)}</td></tr>)}
    </Table>
    <h3>روندهای آزمایشگاهی Pd/CeO₂</h3>
    <Table headers={["شکل کاتالیست", "دما (°C)", "نقاط", "تبدیل ابتدا", "تبدیل انتها", "افت مشاهده‌شده", "افق (ساعت)"]}>
      {d.pd_tos_summary.map((r,i) => <tr key={`${r.shape}-${r.temperature}-${i}`}><td>{r.shape}</td><td>{fa(r.temperature)}</td><td>{fa(r.points)}</td><td>{pct(r.conversion_start)}</td><td>{pct(r.conversion_end)}</td><td>{pct(r.drop)}</td><td>{fa(r.tos_end,1)}</td></tr>)}
    </Table>
    <h3>بنچمارک پایش TEP</h3>
    <div className="grid kpis"><Kpi label="Accuracy" value={pct(t.accuracy)} /><Kpi label="Balanced accuracy" value={pct(t.balanced_accuracy)} /><Kpi label="Macro-F1" value={metric(t.macro_f1)} /><Kpi label="ویژگی / کلاس" value={`${fa(t.features)} / ${fa(t.classes)}`} /></div>
    <SectionNote>{d.note} مدل TEP در حال حاضر صرفاً برای آزمون روش‌شناسی است؛ به علت Macro-F1 پایین و نبود داده مشتری، برای هشدار عملیاتی استفاده نشود.</SectionNote>
  </div>;
}

export function EconomicsEvidence() {
  const d = evidence.economics;
  const e = d.simulation || {};
  return <div className="stack">
    <SectionNote>{d.note}</SectionNote>
    <div className="grid kpis"><Kpi label="شیت‌های CatCost" value={fa(d.catcost.sheet_count)} /><Kpi label="سلول‌های پُرشده" value={fa(d.catcost.cell_count)} /><Kpi label="فرمول‌ها" value={fa(d.catcost.formula_count)} /><Kpi label="محاسبه مالی ویژه سرو" value="انجام نشده" /></div>
    <h3>ساختار مرجع CatCost</h3>
    <div className="grid modules">{d.catcost.sheets.map(s => <article className="card module" key={s}><strong>{s}</strong></article>)}</div>
    <h3>سناریوی نسبی شبیه‌سازی‌شده (نه پول واقعی)</h3>
    <p className="lede">واحد: {e.unit || "شاخص نسبی"}</p>
    <Table headers={["خانواده واکنش", "تعداد نمونه", "فعالیت میانگین", "هزینه ادامه", "هزینه سیاست", "صرفه‌جویی نسبی", "سهم احیا", "سهم تعویض"]}>
      {(e.families || []).map(r => <tr key={r.family}><td>{r.fa}</td><td>{fa(r.charges)}</td><td>{pct(r.mean_activity)}</td><td>{fa(r.continue_cost,1)}</td><td>{fa(r.policy_cost,1)}</td><td>{fa(r.saving_vs_continue,1)}</td><td>{pct(r.regen_share)}</td><td>{pct(r.replace_share)}</td></tr>)}
    </Table>
    <SectionNote>اعداد جدول سناریویی، حاصل داده مصنوعی و فرضیات نمونه‌اند و نباید به‌عنوان صرفه‌جویی واقعی، قیمت کاتالیست، CapEx یا OpEx سرو ارائه شوند. برای مدل اقتصادی معتبر، نرخ خرید، هزینه احیا/تعویض، انرژی، تولید، کیفیت محصول و توقف واحد لازم است.</SectionNote>
  </div>;
}

export function SimulationEvidence() {
  const d = evidence.simulation;
  const names = {activity_r2:"R² پیش‌بینی فعالیت",activity_mae:"MAE فعالیت",selectivity_r2_meoh:"R² انتخاب‌پذیری متانول",spec_auroc:"AUROC انحراف مشخصات",spec_recall_at_30:"Recall در ۳۰٪ هشدار",deact_auroc:"AUROC غیرفعال‌شدن",rul_spearman:"همبستگی رتبه‌ای RUL",optimizer_gain:"بهبود بهینه‌ساز",optimizer_in_envelope:"ماندن در محدوده عملیاتی",rd_spearman:"همبستگی رتبه‌بندی R&D",rd_fail_recall_bottom30:"Recall شکست در ۳۰٪ پایین",regen_agreement:"توافق تصمیم احیا",monitor_recall:"Recall پایش",monitor_precision:"Precision پایش",rca_supplier_hit:"تشخیص تأمین‌کننده در RCA"};
  const summary = d.summary || {};
  return <div className="stack">
    <SectionNote>{d.note}</SectionNote>
    <div className="grid kpis"><Kpi label="Seed شبیه‌سازی" value={fa(d.seed)} /><Kpi label="بچ‌های آزمون" value={fa(summary.batches_test)} /><Kpi label="شارژهای آزمون" value={fa(summary.charges_test)} /><Kpi label="گیت‌های پاس‌شده" value={`${fa(d.gates.filter(g=>g.passed).length)} / ${fa(d.gates.length)}`} /></div>
    <Table headers={["شاخص", "مقدار", "حد پذیرش", "نتیجه"]}>
      {d.gates.map(g => <tr key={g.key}><td>{names[g.key] || g.key}</td><td>{typeof g.value === "boolean" ? (g.value ? "بله" : "خیر") : metric(g.value,3)}</td><td>{typeof g.limit === "boolean" ? (g.limit ? "بله" : "خیر") : `${g.mode === "ge" ? "≥" : "≤"} ${metric(g.limit,3)}`}</td><td><Pill kind={g.passed ? "low" : "critical"}>{g.passed ? "پاس" : "رد"}</Pill></td></tr>)}
    </Table>
    <SectionNote>عبور همه گیت‌ها صرفاً تأیید پروتکل آزمون داخلی روی داده مصنوعی است. برای تبدیل به شواهد معتبر، باید آزمون مستقل روی داده‌های واقعی و خارج از نمونه، با ثبت نسخه مدل و بازبینی مهندسی انجام شود.</SectionNote>
  </div>;
}

export function InternationalBenchmarkEvidence() {
  const d = evidence.benchmark;
  const cols = [["performance","پیش‌بینی عملکرد"],["live_data","داده زنده"],["digital_twin","دوقلوی دیجیتال"],["rnd","تحقیق و توسعه"],["qc","کنترل کیفیت"],["lifecycle","چرخه عمر"]];
  return <div className="stack">
    <SectionNote>{d.note} وضعیت‌ها بر اساس مستندات عمومی و صفحات معرفی محصول ثبت شده‌اند؛ «احراز نشد» به معنی نبود قابلیت نیست.</SectionNote>
    <Table headers={["محصول / عرضه‌کننده", ...cols.map(c=>c[1]), "منبع"]}>
      {d.vendors.map(v => <tr key={v.name}><td>{v.name}</td>{cols.map(([k])=><td key={k}><Pill kind={v[k]==="documented"?"low":v[k]==="simulation_only"||v[k]==="not_connected"?"critical":"watch"}>{BENCH_FA[v[k]] || v[k]}</Pill></td>)}<td><a href={v.source} target="_blank" rel="noreferrer">صفحه مرجع</a></td></tr>)}
    </Table>
  </div>;
}

export function CatalystDatasetsEvidence() {
  const d = evidence.datasets;
  const rows = d.sources || [];
  return <div className="stack">
    <SectionNote>کاتالوگ شامل داده‌های عمومی مجاز، نسخه‌های محلی با محدودیت مجوز، شواهد ادبیات و دو منبع در انتظار دسترسی است. وجود یک رکورد در کاتالوگ به معنی اجازه بازتوزیع یا کاربرد صنعتی نیست.</SectionNote>
    <div className="grid kpis"><Kpi label="منابع ثبت‌شده" value={fa(rows.length)} /><Kpi label="منابع دریافت و نگاشت‌شده" value={fa(rows.filter(x=>x.acquisition_status==="downloaded_and_mapped").length)} /><Kpi label="منابع مسدود / نیافته" value={fa(rows.filter(x=>String(x.acquisition_status).includes("pending")||String(x.acquisition_status).includes("blocked")||String(x.acquisition_status).includes("not_found")).length)} /></div>
    <Table headers={["مجموعه داده", "ردیف / حجم", "کاربرد ماژولی", "وضعیت دریافت", "مجوز / محدودیت", "منبع"]}>
      {rows.map(x => <tr key={x.id}><td><strong>{x.title}</strong><small>{x.id}</small></td><td>{x.rows_label || (x.rows ? fa(x.rows) : "فایل خام موجود نیست")}</td><td>{(x.modules || []).map(k => MODULE_FA[k] || k).join("، ")}</td><td><Pill kind={x.acquisition_status==="downloaded_and_mapped"?"low":"watch"}>{DATA_STATUS_FA[x.acquisition_status] || x.acquisition_status}</Pill></td><td>{x.license}</td><td>{x.doi && x.doi !== "multiple" ? <a href={/^https?:/.test(x.doi) ? x.doi : `https://doi.org/${x.doi}`} target="_blank" rel="noreferrer">مشاهده</a> : "ارجاع چندمنبعی"}</td></tr>)}
    </Table>
  </div>;
}

export function ResearchModelsEvidence() {
  const d = evidence.research_models;
  const rows = Object.entries(d.models || {});
  return <div className="stack">
    <SectionNote>{d.note} فقط مدل‌هایی نمایش داده می‌شوند که گزارش ارزیابی قابل ردیابی دارند. وجود فایل مدل به‌تنهایی به معنی اعتبارسنجی مستقل نیست.</SectionNote>
    <div className="grid kpis"><Kpi label="گزارش‌های مدل / شواهد" value={fa(rows.length)} /><Kpi label="ماژول دارای شواهد پژوهشی" value={`${fa(d.summary.modules_with_research_evidence)} / ${fa(d.summary.modules)}`} /><Kpi label="TRL 5 صنعتی تأییدشده" value="صفر" /></div>
    {rows.map(([key, m]) => <article className="card stack" key={key}>
      <div className="compare"><h3>{MODEL_FA[key] || key}</h3><Pill kind={m.status?.includes("underperformed") || m.status==="literature evidence only" || m.status?.includes("no SARV") ? "watch" : "neutral"}>{m.status || (m.ml_training === false ? "مدل آموزش داده نشده" : "گزارش پژوهشی موجود")}</Pill></div>
      {(m.metrics || m).r2 !== undefined || (m.metrics || m).mae !== undefined ? <div className="grid kpis">{Object.entries(m.metrics || m).filter(([k,v])=>typeof v==="number" && ["r2","mae","rmse","spearman","n_test","n_total","accuracy","balanced_accuracy","macro_f1"].includes(k)).slice(0,9).map(([k,v])=><Kpi key={k} label={k.toUpperCase()} value={fa(v,3)} />)}</div> : null}
      {m.n_test !== undefined ? <p>نمونه آزمون: {fa(m.n_test)} از کل {fa(m.n_total || m.rows || 0)} | تقسیم‌بندی: {m.split || "—"}</p> : null}
      {m.rows !== undefined ? <p>ردیف‌ها: {fa(m.rows)} | ویژگی‌ها: {fa(m.features)} | کلاس‌ها: {fa(m.classes)}</p> : null}
      {m.training_rows !== undefined ? <p>آموزش: {fa(m.training_rows)} | آزمون: {fa(m.test_rows)} | روش: {m.split}</p> : null}
      {m.targets ? <Table headers={["هدف مدل", "MAE", "RMSE", "R²", "Spearman"]}>{Object.entries(m.targets).map(([name,v])=><tr key={name}><td>{name}</td><td>{metric(v.mae,5)}</td><td>{metric(v.rmse,5)}</td><td>{metric(v.r2,4)}</td><td>{metric(v.spearman,4)}</td></tr>)}</Table> : null}
      {m.note ? <p>{m.note}</p> : null}
      {m.scope ? <p>دامنه: {m.scope}</p> : null}
    </article>)}
    <SectionNote>مدل غیرفعال‌شدن فعلاً از baseline ماندگاری بهتر عمل نکرده و RUL معتبر پذیرفته نشده است؛ مدل احیا صرفاً مبتنی بر ادبیات است؛ مدل اقتصاد نیز هنوز خروجی مالی ویژه سرو ندارد.</SectionNote>
  </div>;
}


