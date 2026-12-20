import { useEffect, useState } from "react";
import { api, clearSession, fa, getSession, pct, saveSession } from "./api";
import ModuleReadiness from "./ModuleReadiness";
import { RegenerationEvidence, CustomerMonitoringEvidence, EconomicsEvidence, SimulationEvidence, InternationalBenchmarkEvidence, CatalystDatasetsEvidence, ResearchModelsEvidence } from "./EvidenceModules";

const NAV = [
  ["overview", "نمای کلی"],
  ["readiness", "بلوغ و پوشش داده ۹ ماژول"],
  ["twin", "دوقلوی دیجیتال"],
  ["performance", "پیش‌بینی عملکرد"],
  ["deactivation", "غیرفعال‌شدن"],
  ["optimize", "بهینه‌سازی فرایند"],
  ["rnd", "تحقیق و توسعه"],
  ["quality", "کیفیت تولید"],
  ["regen", "احیا و جایگزینی"],
  ["plants", "پایش واحد مشتری"],
  ["economics", "فنی و اقتصادی"],
  ["evidence", "شواهد شبیه‌سازی"],
  ["benchmark", "بنچمارک بین‌المللی"],
  ["datasets", "داده‌های مرجع کاتالیست"],
  ["researchModels", "مدل‌های پژوهشی واقعی"],
];

const FAMILY_FA = { "H2-SR": "ریفرمینگ بخار هیدروژن", "NH3-SR": "ریفرمینگ اولیه آمونیاک", MEOH: "سنتز متانول", HDS: "هیدروگوگردزدایی", DRI: "ریفرمینگ احیای مستقیم" };
const familyName = (key) => FAMILY_FA[key] || key;
const MODEL_FA = { extra_trees: "درخت‌های بسیار تصادفی", random_forest: "جنگل تصادفی", dummy_median: "خط مبنای میانه", ridge: "رگرسیون ریج" };
const TARGET_FA = { "Conversion (%)": "تبدیل (%)", "Selectivity (%)": "انتخاب‌پذیری (%)", "Yield (%)": "بازده (%)" };
const VALIDATION_FA = {
  "GroupKFold; entire Reference groups held out in each fold": "اعتبارسنجی گروهی؛ در هر دور، گروه‌های مرجع به‌طور کامل کنار گذاشته شدند",
  "GroupKFold; entire workbook campaign sheets held out": "اعتبارسنجی گروهی؛ در هر دور، یک شیت کامل کمپین کنار گذاشته شد",
};
const validationLabel = (value) => VALIDATION_FA[value] || value;

const ACTION = {
  continue: ["ادامه بهره‌برداری", "low"],
  regen: ["احیا", "watch"],
  replace: ["جایگزینی", "critical"],
};

function Pill({ kind, children }) {
  return <span className={`pill ${kind || "neutral"}`}>{children}</span>;
}

function useLoad(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let live = true;
    setData(null);
    setError("");
    api(path)
      .then((payload) => {
        if (live) setData(payload);
      })
      .catch((err) => {
        if (live) setError(err.message);
      });
    return () => {
      live = false;
    };
  }, [path]);
  return { data, error };
}

function Login({ onIn }) {
  const [username, setUsername] = useState("engineer");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      const session = await api("/api/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
      });
      saveSession(session);
      onIn(session);
    } catch (err) {
      setError("ورود انجام نشد. نام کاربری و گذرواژه را دوباره وارد کنید.");
    }
  }

  return (
    <div className="login-wrap">
      <div className="login-card">
        <div className="mark">
          <div className="bead" />
          <div>
            <div className="eyebrow">پتروپالاتوس برای صنایع نفت و گاز سرو</div>
            <h1>CatalystMind AI</h1>
          </div>
        </div>
        <p className="lede">
          سامانه هوشمند مدیریت چرخه عمر کاتالیست و بهینه‌سازی عملکرد فرآیندهای صنعتی. نه ماژول نامه در یک کنسول.
        </p>
        <form onSubmit={submit}>
          <label>
            نام کاربری
            <input value={username} onChange={(e) => setUsername(e.target.value)} />
          </label>
          <label>
            گذرواژه
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          </label>
          {error ? <div className="error">{error}</div> : null}
          <button className="primary" type="submit">ورود</button>
        </form>
        <div className="accounts">
          حساب‌های کاربری و گذرواژه‌ها باید توسط مدیر سامانه در متغیرهای محیطی سرور تنظیم شوند.
        </div>
      </div>
    </div>
  );
}

function Notice() {
  return (
    <div className="notice">
      این نسخه شبیه‌سازی اولیه عملکرد در محیط مرتبط است. داده‌ها بایگانی تولید شرکت سرو، نتیجه تأیید فرمولاسیون، یا اتصال به واحد مشتری نیستند. پنجره دما و نسبت خوراک قاعدهٔ داخلی همین نمونه است.
    </div>
  );
}

function Overview() {
  const { data, error } = useLoad("/api/overview");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال خواندن کارگاه…</p>;
  const k = data.kpis;
  return (
    <div className="stack">
      <Notice />
      <div className="grid kpis">
        <div className="card"><div className="label">بهر آزمون</div><strong>{fa(k.batches)}</strong></div>
        <div className="card"><div className="label">شارژ آزمون</div><strong>{fa(k.charges)}</strong></div>
        <div className="card"><div className="label">انحراف مشخصات</div><strong>{fa(k.spec_fail)}</strong></div>
        <div className="card"><div className="label">افت سریع / هشدار</div><strong>{fa(k.fast)}</strong><em>هشدار مدل {fa(k.alerts)}</em></div>
      </div>
      <div className="grid modules">
        {data.modules.map((item) => (
          <article className="card module" key={item.id}>
            <div className="index">ماژول {item.index}</div>
            <h3>{item.title}</h3>
            <p>{item.text}</p>
          </article>
        ))}
      </div>
    </div>
  );
}

function formFrom(row) {
  return {
    temperature: Number(row.temperature.toFixed(1)),
    pressure: Number(row.pressure.toFixed(2)),
    ratio: Number(row.ratio.toFixed(3)),
    poison: Number(row.poison.toFixed(2)),
    metals: Number(row.metals.toFixed(2)),
    tos: row.tos,
  };
}

function Twin() {
  const loaded = useLoad("/api/charges?scope=test");
  const catalog = useLoad("/api/catalog");
  const [id, setId] = useState("");
  const [form, setForm] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const first = loaded.data?.rows?.[0];
    if (first && !id) {
      setId(first.id);
      setForm(formFrom(first));
    }
  }, [loaded.data, id]);

  const charge = loaded.data?.rows?.find((row) => row.id === id);
  const family = catalog.data?.families?.find((item) => item.id === charge?.family);

  function pick(nextId) {
    const row = loaded.data.rows.find((item) => item.id === nextId);
    setId(nextId);
    setResult(null);
    if (row) {
      setForm(formFrom(row));
    }
  }

  async function run(event) {
    event.preventDefault();
    setError("");
    try {
      const payload = await api("/api/twin", {
        method: "POST",
        body: JSON.stringify({ charge_id: id, ...form }),
      });
      setResult(payload);
    } catch (err) {
      setError(err.message);
    }
  }

  if (loaded.error) return <div className="error">{loaded.error}</div>;
  if (!form || !charge) return <p className="lede">در حال چیدن سناریو…</p>;

  return (
    <div className="stack">
      <Notice />
      <form className="card stack" onSubmit={run}>
        <label>
          شارژ
          <select value={id} onChange={(e) => pick(e.target.value)}>
            {loaded.data.rows.slice(0, 80).map((row) => (
              <option key={row.id} value={row.id}>{row.id} — {row.plant_fa}</option>
            ))}
          </select>
        </label>
        <div className="form-grid">
          <label>دما (°C)<input type="number" step="1" value={form.temperature} onChange={(e) => setForm({ ...form, temperature: Number(e.target.value) })} /></label>
          <label>فشار (bar)<input type="number" step="0.1" value={form.pressure} onChange={(e) => setForm({ ...form, pressure: Number(e.target.value) })} /></label>
          <label>{family?.ratio_fa || "نسبت خوراک"}<input type="number" step="0.01" value={form.ratio} onChange={(e) => setForm({ ...form, ratio: Number(e.target.value) })} /></label>
          <label>گوگرد خوراک (ppm)<input type="number" step="0.1" value={form.poison} onChange={(e) => setForm({ ...form, poison: Number(e.target.value) })} /></label>
          <label>فلزات خوراک (ppm)<input type="number" step="0.1" value={form.metals} onChange={(e) => setForm({ ...form, metals: Number(e.target.value) })} /></label>
          <label>زمان کارکرد (روز)<input type="number" step="1" value={form.tos} onChange={(e) => setForm({ ...form, tos: Number(e.target.value) })} /></label>
        </div>
        {family ? <p className="lede">پنجرهٔ داخلی {family.fa}: دما {fa(family.t_min, 0)} تا {fa(family.t_max, 0)}، فشار {fa(family.p_min, 1)} تا {fa(family.p_max, 1)}، {family.ratio_fa} {fa(family.ratio_min, 2)} تا {fa(family.ratio_max, 2)}.</p> : null}
        <button className="primary" type="submit">اجرای سناریو</button>
        {error ? <div className="error">{error}</div> : null}
      </form>
      {result ? (
        <div className="card">
          <div className="compare">
            <div>
              <h3>این سناریو</h3>
              <p>فعالیت {pct(result.pred_activity)} — انتخاب‌پذیری {pct(result.pred_selectivity)} — بازده {pct(result.pred_yield)}</p>
              <p>{result.in_envelope ? "داخل پنجرهٔ داخلی" : "بیرون پنجرهٔ داخلی"}</p>
            </div>
            <div>
              <h3>نقطهٔ اسمی همین بهر</h3>
              <p>فعالیت {pct(result.nominal_activity)} — انتخاب‌پذیری {pct(result.nominal_selectivity)}</p>
            </div>
          </div>
          <div className="curve">
            {result.curve.map((point) => (
              <div key={point.tos}>
                <div className="label">روز {fa(point.tos)}</div>
                <strong>{pct(point.activity)}</strong>
                <div className="label">انتخاب {pct(point.selectivity)}</div>
              </div>
            ))}
          </div>
          <ul className="note-list">
            {result.drivers.map((line) => <li key={line}>{line}</li>)}
          </ul>
        </div>
      ) : null}
    </div>
  );
}

function TableView({ path, columns }) {
  const { data, error } = useLoad(path);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال خواندن…</p>;
  const rows = data.rows || [];
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>{columns.map((col) => <th key={col.key}>{col.title}</th>)}</tr>
        </thead>
        <tbody>
          {rows.slice(0, 80).map((row) => (
            <tr key={row.id || row.plant_id || row.family}>
              {columns.map((col) => <td key={col.key}>{col.render(row)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Performance() {
  return (
    <div className="stack">
      <Notice />
      <TableView
        path="/api/charges?scope=test"
        columns={[
          { key: "id", title: "شارژ", render: (row) => row.id },
          { key: "plant", title: "واحد", render: (row) => row.plant_fa },
          { key: "family", title: "خانواده", render: (row) => familyName(row.family) },
          { key: "lab", title: "فعالیت آزمایشگاه", render: (row) => pct(row.lab_activity) },
          { key: "act", title: "فعالیت واحد", render: (row) => pct(row.activity) },
          { key: "pred", title: "پیش‌بینی فعالیت", render: (row) => pct(row.pred_activity) },
          { key: "sel", title: "انتخاب‌پذیری", render: (row) => pct(row.selectivity) },
          { key: "psel", title: "پیش‌بینی انتخاب", render: (row) => pct(row.pred_selectivity) },
        ]}
      />
    </div>
  );
}

function Deactivation() {
  return (
    <div className="stack">
      <Notice />
      <TableView
        path="/api/charges?scope=test"
        columns={[
          { key: "id", title: "شارژ", render: (row) => row.id },
          { key: "plant", title: "واحد", render: (row) => row.plant_fa },
          { key: "t", title: "دما", render: (row) => fa(row.temperature, 0) },
          { key: "ratio", title: "نسبت", render: (row) => fa(row.ratio, 2) },
          { key: "poison", title: "گوگرد", render: (row) => fa(row.poison, 1) },
          { key: "fast", title: "افت محقق", render: (row) => <Pill kind={row.fast ? "critical" : "low"}>{row.fast ? "سریع" : "آهسته"}</Pill> },
          { key: "p", title: "احتمال مدل", render: (row) => pct(row.p_fast) },
          { key: "rul", title: "عمر محقق", render: (row) => fa(row.rul, 0) },
          { key: "prul", title: "عمر پیش‌بینی", render: (row) => fa(row.pred_rul, 0) },
        ]}
      />
    </div>
  );
}

function Optimize() {
  const loaded = useLoad("/api/charges?scope=test");
  const [id, setId] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const rows = loaded.data?.rows || [];
    const off = rows.find((row) => row.off_window);
    if (off && !id) setId(off.id);
  }, [loaded.data, id]);

  async function run(event) {
    event.preventDefault();
    setError("");
    try {
      setResult(await api("/api/optimize", { method: "POST", body: JSON.stringify({ charge_id: id }) }));
    } catch (err) {
      setError(err.message);
    }
  }

  if (loaded.error) return <div className="error">{loaded.error}</div>;
  const rows = (loaded.data?.rows || []).filter((row) => row.off_window);
  if (!loaded.data) return <p className="lede">در حال خواندن شارژها…</p>;

  return (
    <div className="stack">
      <Notice />
      <form className="card stack" onSubmit={run}>
        <label>
          شارژ خارج از پنجره
          <select value={id} onChange={(e) => { setId(e.target.value); setResult(null); }}>
            {rows.slice(0, 60).map((row) => (
              <option key={row.id} value={row.id}>{row.id} — {row.plant_fa} — {familyName(row.family)}</option>
            ))}
          </select>
        </label>
        <button className="primary" type="submit">پیشنهاد پنجره</button>
        {error ? <div className="error">{error}</div> : null}
      </form>
      {result ? (
        <div className="card">
          <div className="compare">
            <div>
              <h3>وضع فعلی</h3>
              <p>دما {fa(result.current_temperature, 0)} — فشار {fa(result.current_pressure, 1)} — نسبت {fa(result.current_ratio, 2)}</p>
              <p>فعالیت {pct(result.current_activity)} — انتخاب‌پذیری {pct(result.current_selectivity)}</p>
            </div>
            <div>
              <h3>پیشنهاد داخل پنجره</h3>
              <p>دما {fa(result.temperature, 0)} — فشار {fa(result.pressure, 1)} — نسبت {fa(result.ratio, 2)}</p>
              <p>فعالیت {pct(result.pred_activity)} — انتخاب‌پذیری {pct(result.pred_selectivity)}</p>
              <Pill kind={result.in_envelope ? "low" : "critical"}>{result.in_envelope ? "داخل پنجره" : "بیرون پنجره"}</Pill>
            </div>
          </div>
          <ul className="note-list">{result.notes.map((line) => <li key={line}>{line}</li>)}</ul>
        </div>
      ) : null}
    </div>
  );
}

function Rnd() {
  const { data, error } = useLoad("/api/batches?scope=test");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال رتبه‌بندی فرمولاسیون…</p>;
  const rows = [...data.rows].sort((a, b) => b.pred_lab - a.pred_lab);
  const cut = Math.max(1, Math.round(rows.length * 0.3));
  return (
    <div className="stack">
      <Notice />
      <p className="lede">اولویت از شرایط ساخت و ماده اولیه برآورد شده است. ۳۰٪ پایین فهرست برای آزمون بعدی عقب می‌رود. تصمیم فرمولاسیون با کارشناس و آزمون تخصصی می‌ماند.</p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>رتبه</th><th>بهر</th><th>خانواده</th><th>کلسیناسیون نسبی</th><th>فلز ماده</th><th>پیش‌بینی فعالیت</th><th>فعالیت محقق آزمون</th><th>صف آزمون</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, 80).map((row, index) => (
              <tr key={row.id}>
                <td>{fa(index + 1)}</td>
                <td>{row.id}</td>
                <td>{familyName(row.family)}</td>
                <td>{fa(row.calcination_rel, 2)}</td>
                <td>{fa(row.raw_metal_rel, 2)}</td>
                <td>{pct(row.pred_lab)}</td>
                <td>{pct(row.lab_activity)}</td>
                <td><Pill kind={index >= rows.length - cut ? "watch" : "low"}>{index >= rows.length - cut ? "عقب بیفتد" : "در صف بماند"}</Pill></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Quality() {
  const [event, setEvent] = useState("crush");
  const batches = useLoad("/api/batches?scope=test&spec=fail");
  const causes = useLoad(`/api/rca?event=${event}`);
  return (
    <div className="stack">
      <Notice />
      <div className="filters">
        <select value={event} onChange={(e) => setEvent(e.target.value)}>
          <option value="crush">افت استحکام</option>
          <option value="bet">افت سطح ویژه</option>
          <option value="metal">انحراف فلز فعال</option>
          <option value="moisture">رطوبت</option>
          <option value="spec">هر انحراف مشخصات</option>
          <option value="fast">افت سریع در واحد</option>
        </select>
      </div>
      {causes.error ? <div className="error">{causes.error}</div> : null}
      {causes.data ? (
        <div className="card">
          <h3>عامل‌های پرتکرار</h3>
          {(causes.data.rows || []).map((row) => (
            <div className="driver" key={row.id}>
              <span>{row.title}</span>
              <span>لیفت {fa(row.lift, 1)} — تکیه {fa(row.support)}</span>
            </div>
          ))}
          {causes.data.rows?.length ? null : <p className="lede">برای این رویداد عاملی با تکیهٔ کافی پیدا نشد.</p>}
        </div>
      ) : <p className="lede">در حال تحلیل علت…</p>}
      {batches.data ? (
        <div className="scroll">
          <table>
            <thead>
              <tr><th>بهر</th><th>خانواده</th><th>تأمین‌کننده</th><th>احتمال انحراف</th><th>علت محقق</th></tr>
            </thead>
            <tbody>
              {batches.data.rows.slice(0, 40).map((row) => (
                <tr key={row.id}>
                  <td>{row.id}</td>
                  <td>{row.family}</td>
                  <td>{row.supplier}</td>
                  <td>{pct(row.p_spec)}</td>
                  <td>{(row.fail_reasons || []).map((item) => ({ metal: "فلز فعال", bet: "سطح ویژه", crush: "استحکام", moisture: "رطوبت", d50: "اندازه ذره", pore: "حجم تخلخل" }[item] || item)).join("، ") || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}

function Regen() {
  return (
    <div className="stack">
      <Notice />
      <TableView
        path="/api/charges?scope=test"
        columns={[
          { key: "id", title: "شارژ", render: (row) => row.id },
          { key: "plant", title: "واحد", render: (row) => row.plant_fa },
          { key: "act", title: "فعالیت", render: (row) => pct(row.activity) },
          { key: "lab", title: "آزمایشگاه", render: (row) => pct(row.lab_activity) },
          { key: "rev", title: "احتمال احیاپذیری", render: (row) => pct(row.p_reversible) },
          { key: "cost", title: "هزینهٔ نسبی", render: (row) => fa(row.pred_cost, 0) },
          { key: "action", title: "اقدام", render: (row) => {
            const [label, kind] = ACTION[row.pred_action] || [row.pred_action, "neutral"];
            return <Pill kind={kind}>{label}</Pill>;
          } },
        ]}
      />
    </div>
  );
}

function Plants() {
  return (
    <div className="stack">
      <Notice />
      <TableView
        path="/api/plants"
        columns={[
          { key: "id", title: "واحد", render: (row) => row.plant_fa },
          { key: "fa", title: "خانواده", render: (row) => row.fa },
          { key: "n", title: "شارژ", render: (row) => fa(row.charges) },
          { key: "lab", title: "میانگین آزمایشگاه", render: (row) => pct(row.mean_lab) },
          { key: "act", title: "میانگین واحد", render: (row) => pct(row.mean_activity) },
          { key: "gap", title: "فاصله", render: (row) => pct(row.mean_gap) },
          { key: "fast", title: "افت محقق", render: (row) => fa(row.fast_observed) },
          { key: "alerts", title: "هشدار", render: (row) => <Pill kind={row.alerts ? "critical" : "low"}>{fa(row.alerts)}</Pill> },
        ]}
      />
    </div>
  );
}

function Economics() {
  const { data, error } = useLoad("/api/economics");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال جمع هزینه…</p>;
  return (
    <div className="stack">
      <Notice />
      <p className="lede">{data.unit}. میانگین صرفه‌جویی سیاست نسبت به ادامهٔ بدون اقدام: {fa(data.saving_vs_continue, 0)}.</p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>خانواده</th><th>فعالیت</th><th>ادامه</th><th>سیاست</th><th>صرفه‌جویی</th><th>سهم احیا</th><th>سهم تعویض</th>
            </tr>
          </thead>
          <tbody>
            {data.families.map((row) => (
              <tr key={row.family}>
                <td>{row.fa}</td>
                <td>{pct(row.mean_activity)}</td>
                <td>{fa(row.continue_cost, 0)}</td>
                <td>{fa(row.policy_cost, 0)}</td>
                <td>{fa(row.saving_vs_continue, 0)}</td>
                <td>{pct(row.regen_share)}</td>
                <td>{pct(row.replace_share)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Evidence() {
  const { data, error } = useLoad("/api/evidence");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال خواندن پروتکل…</p>;
  const report = data.report;
  return (
    <div className="stack">
      <Notice />
      <p className="lede">دانهٔ نمایش {fa(report.seed)}. آستانه‌ها پیش از اجرا در پروتکل ثبت شده‌اند.</p>
      <div className="scroll">
        <table>
          <thead>
            <tr><th>شاخص</th><th>مقدار</th><th>آستانه</th><th>نتیجه</th></tr>
          </thead>
          <tbody>
            {report.gates.map((gate) => {
              const limit = gate.mode === "ge" ? `≥ ${fa(gate.limit, gate.limit < 1 ? 2 : 0)}` : gate.mode === "le" ? `≤ ${fa(gate.limit, 2)}` : "بله";
              const value = typeof gate.value === "boolean" ? (gate.value ? "بله" : "خیر") : fa(gate.value, 3);
              return (
                <tr key={gate.key}>
                  <td>{data.labels[gate.key]}</td>
                  <td>{value}</td>
                  <td>{limit}</td>
                  <td><Pill kind={gate.passed ? "low" : "critical"}>{gate.passed ? "قبول" : "رد"}</Pill></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}


function Benchmark() {
  const { data, error } = useLoad("/api/benchmark");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال دریافت بنچمارک…</p>;
  const labels = {
    documented: "مستند شده",
    partial: "جزئی",
    not_publicly_established: "احراز عمومی نشد",
    simulation_only: "فقط شبیه‌سازی",
    not_connected: "متصل نیست",
  };
  const columns = [
    ["performance", "پیش‌بینی عملکرد"], ["live_data", "داده زنده"],
    ["digital_twin", "دوقلوی دیجیتال"], ["rnd", "تحقیق و توسعه"],
    ["qc", "کنترل کیفیت"], ["lifecycle", "چرخه عمر"],
  ];
  return (
    <div className="stack">
      <div className="notice">{data.disclaimer}</div>
      <div className="scroll">
        <table>
          <thead><tr><th>محصول</th>{columns.map(([key, title]) => <th key={key}>{title}</th>)}<th>منبع</th></tr></thead>
          <tbody>{data.vendors.map((vendor) => (
            <tr key={vendor.name}>
              <td>{vendor.name}</td>
              {columns.map(([key]) => <td key={key}><Pill kind={vendor[key] === "documented" ? "low" : vendor[key] === "simulation_only" || vendor[key] === "not_connected" ? "critical" : "watch"}>{labels[vendor[key]] || vendor[key]}</Pill></td>)}
              <td><a href={vendor.source} target="_blank" rel="noreferrer">مشاهده</a></td>
            </tr>
          ))}</tbody>
        </table>
      </div>
      <p className="lede">«احراز عمومی نشد» به معنی فقدان قابلیت نیست؛ فقط در منبع بررسی‌شده مستند نشده است. این جدول بنچمارک قابلیت‌هاست، نه مقایسه دقت یا قیمت.</p>
    </div>
  );
}

function PublicDatasets() {
  const { data, error } = useLoad("/api/datasets");
  const [snapshot, setSnapshot] = useState(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const current = snapshot || data;

  async function refresh() {
    setBusy(true);
    setMessage("");
    try {
      const result = await api("/api/datasets/refresh", { method: "POST" });
      setSnapshot(result);
      const ok = result.results.filter((item) => item.ok).length;
      setMessage(`دریافت موفق ${fa(ok)} از ${fa(result.results.length)} مجموعه داده.`);
    } catch (err) {
      setMessage(`دریافت داده ناموفق بود: ${err.message}`);
    } finally {
      setBusy(false);
    }
  }

  if (error && !current) return <div className="error">{error}</div>;
  if (!current) return <p className="lede">در حال بررسی منابع داده…</p>;
  return (
    <div className="stack">
      <div className="notice">
        داده‌های عمومی در این صفحه با منشأ، دامنه شیمیایی و نوع داده ثبت می‌شوند. دانلودشدن به معنی تأیید کاربرد در واحد سرو یا آموزش خودکار مدل نیست. داده‌های DFT، آزمایشگاهی و عملیاتی نباید در یک هدف پیش‌بینی ادغام شوند.
      </div>
      <div className="card stack">
        <div className="compare">
          <div><h3>مخزن داده عمومی</h3><p>مسیر سرور: {current.directory}</p></div>
          <div><button className="primary" type="button" disabled={busy} onClick={refresh}>{busy ? "در حال دریافت…" : "دانلود / به‌روزرسانی داده‌ها"}</button></div>
        </div>
        {message ? <p className="lede">{message}</p> : null}
        {current.training_policy ? <p className="lede">{current.training_policy}</p> : null}
      </div>
      <div className="grid modules">
        {current.datasets.map((item) => (
          <article className="card module" key={item.id}>
            <div className="index">{item.kind}</div>
            <h3>{item.title}</h3>
            <p>{item.domain}</p>
            <p>وضعیت: <Pill kind={item.downloaded ? "low" : "watch"}>{item.status_label || (item.downloaded ? "فایل داده دریافت شده" : "فایل خام دریافت نشده")}</Pill></p>
            <p>تعداد ردیف‌های داده: {item.rows_label || item.inspection?.rows_label || (item.inspection ? fa(item.inspection.total_data_rows_across_sheets) : item.files ? `${fa(item.files.length)} فایل خام` : "پس از دریافت مشخص می‌شود")}</p>
            <p>حجم: {item.bytes ? fa(item.bytes) + " بایت" : "—"}</p>
            <p>آخرین دریافت: {item.downloaded_at ? new Date(item.downloaded_at).toLocaleString("fa-IR") : "—"}</p>
            <p>کاربرد مجاز مدل‌سازی: {item.target_use}</p>
            {(item.modules_fa || item.modules)?.length ? <p>ماژول‌های مقصد: {(item.modules_fa || item.modules).join("، ")}</p> : null}
            {item.raw_data_paths?.map((path) => <small key={path}>{path}</small>)}
            {item.metadata_path ? <small>مسیر فراداده: {item.metadata_path}</small> : null}
            {item.inventory_path ? <small>فهرست ساختاری: {item.inventory_path}</small> : null}
            {item.access_blocker ? <p>{item.access_blocker}</p> : null}
            <p>مجوز: {item.license}</p>
            <p><a href={item.source} target="_blank" rel="noreferrer">رکورد / منبع اصلی</a></p>
            <small>{item.citation}</small>
          </article>
        ))}
      </div>
      {snapshot?.results?.some((item) => !item.ok) ? (
        <div className="error">{snapshot.results.filter((item) => !item.ok).map((item) => `${item.id}: ${item.error}`).join(" | ")}</div>
      ) : null}
    </div>
  );
}



function ResearchModels() {
  const { data, error } = useLoad("/api/research-models");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال خواندن ارزیابی مدل‌های پژوهشی…</p>;
  if (data.status === "not_trained") {
    return <div className="notice">{data.message} این بخش پس از اجرای اعتبارسنجی گروهی منابع، نتایج را نمایش می‌دهد.</div>;
  }
  return (
    <div className="stack">
      <div className="notice">
        این مدل‌ها فقط برای پژوهش هیدروژناسیون انتخابی بنزن به سیکلوهگزن هستند؛ داده‌ها از منابع ادبیات گردآوری شده‌اند و مدل عملیاتی کاتالیست سرو محسوب نمی‌شوند. اعتبارسنجی با نگه‌داشتن کامل گروه‌های Reference انجام شده است.
      </div>
      <div className="card stack">
        <h3>پروتکل داده و اعتبارسنجی</h3>
        <p>رکوردهای یکتا: {fa(data.unique_records_used)} | تکراری‌های دقیق حذف‌شده: {fa(data.exact_duplicate_rows_removed)} | ردیف‌های خالی: {fa(data.blank_rows_skipped)}</p>
        <p>گروه‌های منبع: {fa(data.reference_groups.length)} | روش: {validationLabel(data.validation)}</p>
        <p>زمان اجرا: {new Date(data.generated_at).toLocaleString("fa-IR")}</p>
      </div>
      <div className="grid modules">
        {Object.entries(data.targets).map(([target, item]) => (
          <article className="card module" key={target}>
            <div className="index">هدف پژوهشی — درصد</div>
            <h3>{TARGET_FA[target] || target}</h3>
            <p>وضعیت مدل: <Pill kind={item.selected_model ? "low" : "watch"}>{MODEL_FA[item.selected_model] || item.selected_model || "بهبود معتبر نسبت به خط مبنا ندارد"}</Pill></p>
            <p>بهبود RMSE نسبت به خط مبنا: {(item.candidate_rmse_gain_vs_baseline * 100).toFixed(2)}٪ | فولدهای بهتر: {fa(item.folds_better_than_baseline)} از ۵</p>
            <p>تعداد نمونه: {fa(item.n)}</p>
            {Object.entries(item.models).map(([name, result]) => (
              <div className="benchmark-row" key={name}>
                <strong>{MODEL_FA[name] || name}</strong>
                <span>MAE: {result.out_of_reference_cv.mae.toFixed(3)}</span>
                <span>RMSE: {result.out_of_reference_cv.rmse.toFixed(3)}</span>
                <span>R²: {result.out_of_reference_cv.r2.toFixed(3)}</span>
              </div>
            ))}
          </article>
        ))}
      </div>
      <div className="notice">
        محدودیت: فقط شش گروه مرجع در مجموعه داده وجود دارد؛ بنابراین عدم‌قطعیت ارزیابی بالاست. این نتایج برآورد پژوهشی داخلی‌اند، نه اعتبارسنجی مستقل یا تضمین تعمیم به واحد صنعتی.
      </div>
      <p><a href="https://github.com/parsasohrab1/inno-sarv-oil-gas/blob/main/reports/benzene_cyclohexene_model_evaluation.json" target="_blank" rel="noreferrer">گزارش کامل ارزیابی مدل‌ها در GitHub</a></p>
    </div>
  );
}

function EthResearchModels() {
  const { data, error } = useLoad("/api/research-models/eth");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p className="lede">در حال خواندن مدل پژوهشی ETH…</p>;
  if (data.status === "not_trained") return <div className="notice">{data.message}</div>;
  return (
    <div className="stack">
      <div className="notice">
        این مدل به‌صورت مستقل برای سنتز الکل‌های بالاتر ارزیابی شده است. ورودی‌ها فقط ترکیب واقعی XRF و شرایط واقعی واکنش‌اند؛ ستون‌های ترکیب پیشنهادی، STY پیش‌بینی‌شده و acquisition function وارد ویژگی‌ها نشده‌اند. این مدل برای واحد سرو تأیید نشده است.
      </div>
      <div className="card stack">
        <h3>دامنه و اعتبارسنجی</h3>
        <p>رکورد کامل: {fa(data.complete_measured_records_used)} | گروه‌های کمپین: {fa(data.campaign_groups.length)} | ردیف خالی: {fa(data.blank_rows_skipped)}</p>
        <p>هدف: فعالیت اندازه‌گیری‌شده — STYHA (میلی‌گرم بر ساعت به‌ازای گرم کاتالیست)</p>
        <p>اعتبارسنجی: {validationLabel(data.validation)}</p>
        <p>مدل منتخب: <Pill kind={data.selected_model ? "low" : "watch"}>{MODEL_FA[data.selected_model] || data.selected_model || "بهبود معتبر نسبت به خط مبنا ندارد"}</Pill></p>
        <p>بهبود RMSE نسبت به خط مبنا: {(data.candidate_rmse_gain_vs_baseline * 100).toFixed(2)}٪ | فولدهای بهتر: {fa(data.folds_better_than_baseline)} از ۵</p>
      </div>
      <div className="card stack">
        <h3>مقایسه مدل‌ها — MAE / RMSE / R²</h3>
        {Object.entries(data.models).map(([name, result]) => (
          <div className="benchmark-row" key={name}>
            <strong>{name}</strong>
            <span>MAE: {result.out_of_campaign_cv.mae.toFixed(3)}</span>
            <span>RMSE: {result.out_of_campaign_cv.rmse.toFixed(3)}</span>
            <span>R²: {result.out_of_campaign_cv.r2.toFixed(3)}</span>
          </div>
        ))}
      </div>
      <div className="notice">محدودیت: فقط پنج شیت کمپین برای اعتبارسنجی گروهی وجود دارد؛ نتایج برآورد پژوهشی با عدم‌قطعیت بالا هستند و اعتبارسنجی مستقل آینده‌نگر محسوب نمی‌شوند.</div>
      <p><a href="https://github.com/parsasohrab1/inno-sarv-oil-gas/blob/main/reports/eth_higher_alcohol_model_evaluation.json" target="_blank" rel="noreferrer">گزارش کامل ارزیابی مدل ETH در GitHub</a></p>
    </div>
  );
}

function LiveStatus({ status, error }) {
  if (error) return <div className="live-banner live-error">وضعیت داده: خطا در دریافت — {error}</div>;
  if (!status) return <div className="live-banner">در حال بررسی وضعیت منابع داده…</div>;
  return (
    <section className="live-panel">
      <div className="live-summary">
        <strong>پایش وضعیت داشبورد</strong>
        <Pill kind="critical">شبیه‌سازی؛ بدون اتصال زنده به سرو</Pill>
        <span>بررسی سرویس: {new Date(status.checked_at).toLocaleTimeString("fa-IR")}</span>
        <span>داده نمونه از زمان راه‌اندازی: {new Date(status.data_generated_at).toLocaleString("fa-IR")}</span>
      </div>
      <div className="live-grid">
        {status.modules.map((item) => (
          <div className="live-item" key={item.id}>
            <strong>{item.title}</strong>
            <Pill kind="critical">منبع متصل نیست</Pill>
            <small>{item.source_label}</small>
          </div>
        ))}
      </div>
      <small>این نوار هر ۵ ثانیه وضعیت سرویس را بررسی می‌کند؛ تازه‌سازی وضعیت به معنی ورود داده جدید از تجهیزات یا واحد تولیدی نیست.</small>
    </section>
  );
}


const PAGES = {
  overview: Overview,
  readiness: ModuleReadiness,
  twin: Twin,
  performance: Performance,
  deactivation: Deactivation,
  optimize: Optimize,
  rnd: Rnd,
  quality: Quality,
  regen: RegenerationEvidence,
  plants: CustomerMonitoringEvidence,
  economics: EconomicsEvidence,
  evidence: SimulationEvidence,
  benchmark: InternationalBenchmarkEvidence,
  datasets: CatalystDatasetsEvidence,
  researchModels: ResearchModelsEvidence,
  ethModels: EthResearchModels,
};

export default function App() {
  const [session, setSession] = useState(() => getSession());
  const [view, setView] = useState("overview");
  const [liveStatus, setLiveStatus] = useState(null);
  const [liveError, setLiveError] = useState("");

  useEffect(() => {
    const onOut = () => setSession(null);
    window.addEventListener("cmai-logout", onOut);
    return () => window.removeEventListener("cmai-logout", onOut);
  }, []);

  useEffect(() => {
    if (!session) {
      setLiveStatus(null);
      return undefined;
    }
    let active = true;
    const refresh = async () => {
      try {
        const payload = await api("/api/live-status");
        if (active) {
          setLiveStatus(payload);
          setLiveError("");
        }
      } catch (err) {
        if (active) setLiveError(err.message);
      }
    };
    refresh();
    const timer = window.setInterval(refresh, 5000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [session]);

  if (!session) return <Login onIn={setSession} />;
  const Page = PAGES[view] || Overview;
  const title = NAV.find((item) => item[0] === view)?.[1] || "";

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">
          <strong>CatalystMind</strong>
          <small>نفت و گاز سرو</small>
        </div>
        <nav>
          {NAV.map(([id, label]) => (
            <button key={id} className={view === id ? "active" : ""} onClick={() => setView(id)}>{label}</button>
          ))}
        </nav>
        <div className="role">
          <span>{session.role}</span>
          <button className="ghost" onClick={async () => { try { await api("/api/logout", { method: "POST" }); } catch { /* clear local session even if the server is unreachable */ } clearSession(); setSession(null); }}>خروج</button>
        </div>
      </aside>
      <main className="main">
        <div className="top">
          <h1>{title}</h1>
        </div>
        <LiveStatus status={liveStatus} error={liveError} />
        <Page />
      </main>
    </div>
  );
}
