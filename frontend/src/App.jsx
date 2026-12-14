import { useEffect, useMemo, useState } from "react";
import { api, clearSession, fa, getSession, pct, saveSession } from "./api";

const VIEWS = [
  ["overview", "پیشخوان"],
  ["seams", "درزهای جوش"],
  ["optimize", "بهینه‌سازی پارامتر"],
  ["rca", "علل ریشه‌ای"],
  ["inspection", "اولویت آزمون"],
  ["welders", "جوشکاران"],
  ["evidence", "شواهد TRL ۵"],
];

const GATE_FA = {
  auroc_test: "AUROC کارگاه ارزیابی",
  auroc_in_wps: "AUROC داخل دستورالعمل",
  auroc_wps_baseline_in_wps: "سقف چک‌لیست WPS",
  wind_ablation_gap: "افت با حذف باد",
  recall_at_30: "بازیابی در ۳۰٪ بالا",
  optimizer_reduction: "کاهش احتمال نسبت به WPS",
  optimizer_in_envelope: "پیشنهاد داخل پنجره حرارت",
  inspection_recall: "بازیابی آزمون",
  inspection_weighted: "بازیابی وزن‌شده",
  rca_hit: "شناسایی W-07 در 6G",
};

function Pill({ band, children }) {
  return <span className={`pill ${band || "neutral"}`}>{children}</span>;
}

function Bars({ items }) {
  const rows = (items || []).slice(0, 4);
  return (
    <div className="bars">
      {rows.map((item) => (
        <div className="bar-row" key={item.key || item.label}>
          <span>{item.label}</span>
          <div className="track"><div className="fill" style={{ width: `${Math.min(100, item.p * 100)}%` }} /></div>
          <span>{pct(item.p)}</span>
        </div>
      ))}
    </div>
  );
}

function Login({ onDone }) {
  const [username, setUsername] = useState("inspector");
  const [password, setPassword] = useState("sarv-qc");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      const session = await api("/api/login", { method: "POST", body: JSON.stringify({ username, password }) });
      saveSession(session);
      onDone(session);
    } catch (err) {
      setError(err.status === 401 ? "نام کاربری یا گذرواژه نادرست است." : "ارتباط با سرویس برقرار نشد.");
    }
  }

  return (
    <div className="login-wrap">
      <div className="login-card">
        <div className="mark">
          <div className="bead" />
          <div>
            <div className="eyebrow">پتروپالاتوس برای صنایع نفت و گاز سرو</div>
            <strong>WDQP</strong>
          </div>
        </div>
        <h1>پیش‌بینی نقص جوش، پیش از آزمون</h1>
        <p className="lede">کنسول چهار ماژول ساخت تجهیزات تحت فشار: احتمال نقص، تنظیم پارامتر، علت تکرار، و اولویت آزمون.</p>
        <form onSubmit={submit}>
          <label>نام کاربری<input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" /></label>
          <label>گذرواژه<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" /></label>
          {error ? <div className="error">{error}</div> : null}
          <button className="primary" type="submit">ورود به کارگاه ارزیابی</button>
        </form>
        <div className="accounts">
          <span>حساب‌های آزمایشی همین نسخه</span>
          <span><code>inspector / sarv-qc</code> بازرس</span>
          <span><code>manager / sarv-prod</code> تولید</span>
          <span><code>engineer / sarv-weld</code> مهندسی جوش</span>
        </div>
      </div>
    </div>
  );
}

function Overview({ onOpen }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api("/api/overview").then(setData).catch((err) => setError(err.message));
  }, []);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <p>در حال خواندن کارگاه…</p>;
  const k = data.kpis;
  return (
    <>
      <div className="top">
        <div>
          <div className="eyebrow">{data.company}</div>
          <h1>{data.headline}</h1>
        </div>
      </div>
      <div className="notice">{data.notice}</div>
      <div className="grid kpis">
        <article className="card"><div className="label">درزهای کارگاه ارزیابی</div><strong>{fa(k.test_seams)}</strong></article>
        <article className="card"><div className="label">درزهای پرریسک</div><strong>{fa(k.critical_seams)}</strong><em>باند بالا و بحرانی</em></article>
        <article className="card"><div className="label">تفکیک پیش‌بینی</div><strong>{fa(k.auroc, 2)}</strong><em>داخل WPS {fa(k.auroc_in_wps, 2)}</em></article>
        <article className="card"><div className="label">بازیابی آزمون</div><strong>{pct(k.inspection_recall)}</strong><em>انتخاب یکنواخت {pct(k.inspection_random)}</em></article>
      </div>
      <div className="grid modules">
        {data.modules.map((item, index) => (
          <article className="card module" key={item.id}>
            <div className="index">{fa(index + 1)}</div>
            <h3>{item.title}</h3>
            <p>{item.text}</p>
          </article>
        ))}
      </div>
      <div className="two">
        <article className="card">
          <h3>برخورد پیش‌بینی و نتیجه آزمون</h3>
          <div className="bars" style={{ marginTop: 12 }}>
            {[
              ["برخورد درست", data.confusion.hit],
              ["هشدار اضافه", data.confusion.false_alarm],
              ["از دست رفته", data.confusion.miss],
              ["سالمِ بی‌هشدار", data.confusion.sound_clear],
            ].map(([label, value]) => (
              <div className="bar-row" key={label}>
                <span>{label}</span>
                <div className="track"><div className="fill" style={{ width: `${(value / k.test_seams) * 100}%` }} /></div>
                <span>{fa(value)}</span>
              </div>
            ))}
          </div>
        </article>
        <article className="card">
          <h3>بالاترین احتمال نقص</h3>
          <table>
            <tbody>
              {data.top_seams.map((seam) => (
                <tr key={seam.seam_id} className="clickable" onClick={() => onOpen(seam.seam_id)}>
                  <td>{seam.equipment_tag}</td>
                  <td>{seam.seam_id}</td>
                  <td><Pill band={seam.band}>{pct(seam.p_defect)}</Pill></td>
                </tr>
              ))}
            </tbody>
          </table>
        </article>
      </div>
    </>
  );
}

function Seams({ onOpen }) {
  const [items, setItems] = useState([]);
  const [band, setBand] = useState("");
  const [q, setQ] = useState("");
  const [error, setError] = useState("");
  useEffect(() => {
    const params = new URLSearchParams();
    if (band) params.set("band", band);
    if (q) params.set("q", q);
    api(`/api/seams?${params.toString()}`).then((res) => setItems(res.items)).catch((err) => setError(err.message));
  }, [band, q]);
  return (
    <>
      <div className="top"><h1>درزهای جوش</h1></div>
      <div className="filters">
        <input placeholder="جست‌وجوی درز، تجهیز، جوشکار" value={q} onChange={(e) => setQ(e.target.value)} />
        <select value={band} onChange={(e) => setBand(e.target.value)}>
          <option value="">همه باندها</option>
          <option value="critical">بحرانی</option>
          <option value="high">بالا</option>
          <option value="watch">مراقبت</option>
          <option value="low">پایین</option>
        </select>
      </div>
      {error ? <div className="error">{error}</div> : null}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>درز</th><th>تجهیز</th><th>فرآیند</th><th>جنس</th><th>ضخامت</th><th>موقعیت</th><th>جوشکار</th><th>احتمال</th><th>آزمون</th>
            </tr>
          </thead>
          <tbody>
            {items.map((seam) => (
              <tr key={seam.seam_id} className="clickable" onClick={() => onOpen(seam.seam_id)}>
                <td>{seam.seam_id}</td>
                <td>{seam.equipment_tag}<div className="label">{seam.equipment_title}</div></td>
                <td>{seam.process_fa}</td>
                <td>{seam.material}</td>
                <td>{fa(seam.thickness, 1)}</td>
                <td>{seam.position}</td>
                <td>{seam.welder_id}</td>
                <td><Pill band={seam.band}>{seam.band_fa} · {pct(seam.p_defect)}</Pill></td>
                <td>{seam.seam_defect ? (seam.defect_types_fa.join("، ") || "نقص") : "سالم"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function SeamDetail({ seamId, onBack }) {
  const [data, setData] = useState(null);
  const [form, setForm] = useState(null);
  const [alt, setAlt] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api(`/api/seams/${seamId}`).then((res) => {
      setData(res);
      const top = res.passes.reduce((best, row) => (row.p_defect > best.p_defect ? row : best), res.passes[0]);
      setForm({
        current: Math.round(top.current),
        voltage: Math.round(top.voltage * 10) / 10,
        speed: Math.round(top.speed),
        preheat: Math.round(top.preheat),
        humidity: Math.round(top.humidity),
        wind: Math.round(top.wind * 10) / 10,
        low_hydrogen: top.low_hydrogen,
        pwht: top.pwht,
      });
    }).catch((err) => setError(err.message));
  }, [seamId]);

  async function runWhatIf(event) {
    event.preventDefault();
    setAlt(await api("/api/what-if", { method: "POST", body: JSON.stringify({ seam_id: seamId, ...form }) }));
  }

  if (error) return <div className="error">{error}</div>;
  if (!data || !form) return <p>در حال خواندن درز…</p>;
  const card = data.card;
  const shown = alt || { p_defect: card.p_defect, band: card.band, band_fa: card.band_fa, bars: data.bars, heat_input: data.passes[0].heat_input, in_wps: card.in_wps, method: "" };
  return (
    <>
      <button className="back" onClick={onBack}>بازگشت به فهرست</button>
      <div className="top">
        <div>
          <div className="eyebrow">{card.equipment_title} · {card.service}</div>
          <h1>{card.seam_id}</h1>
        </div>
        <Pill band={shown.band}>{shown.band_fa} · {pct(shown.p_defect)}</Pill>
      </div>
      <div className="split">
        <article className="card">
          <h3>سهم انواع نقص</h3>
          <div style={{ marginTop: 12 }}><Bars items={shown.bars || data.bars} /></div>
          <p className="lede" style={{ marginTop: 12 }}>
            {card.process_fa} · {card.material_fa} · ضخامت {fa(card.thickness, 1)} میلی‌متر · موقعیت {card.position} · جوشکار {card.welder_id}
          </p>
          {shown.method ? <p style={{ marginTop: 8 }}>روش پیشنهادی آزمون: {shown.method}</p> : null}
        </article>
        <article className="card">
          <h3>چه چیزی احتمال را بالا برده</h3>
          {(data.drivers.length ? data.drivers : [{ label: "عامل برجسته‌ای نسبت به حالت مرجع دیده نشد", delta: 0 }]).map((driver) => (
            <div className="driver" key={driver.label}>
              <span>{driver.label}</span>
              <strong>{driver.delta ? pct(driver.delta) : ""}</strong>
            </div>
          ))}
        </article>
      </div>
      <article className="card" style={{ marginTop: 14 }}>
        <h3>اگر پارامتر عوض شود</h3>
        <form onSubmit={runWhatIf} className="form-grid" style={{ marginTop: 12 }}>
          {[
            ["current", "جریان (آمپر)"],
            ["voltage", "ولتاژ"],
            ["speed", "سرعت (میلی‌متر بر دقیقه)"],
            ["preheat", "پیش‌گرم (°C)"],
            ["humidity", "رطوبت (%)"],
            ["wind", "باد (متر بر ثانیه)"],
          ].map(([key, label]) => (
            <label key={key}>{label}<input type="number" step="0.1" value={form[key]} onChange={(e) => setForm({ ...form, [key]: Number(e.target.value) })} /></label>
          ))}
          <div className="checks">
            <label><input type="checkbox" checked={form.low_hydrogen} onChange={(e) => setForm({ ...form, low_hydrogen: e.target.checked })} />کم‌هیدروژن</label>
            <label><input type="checkbox" checked={form.pwht} onChange={(e) => setForm({ ...form, pwht: e.target.checked })} />عملیات حرارتی</label>
          </div>
          <button className="primary" type="submit">محاسبه احتمال جدید</button>
        </form>
        {alt ? <p style={{ marginTop: 12 }}>احتمال از {pct(alt.base_p)} به {pct(alt.p_defect)} رسید. حرارت ورودی {fa(alt.heat_input, 2)} کیلوژول بر میلی‌متر.</p> : null}
      </article>
      <div className="scroll" style={{ marginTop: 14 }}>
        <table>
          <thead><tr><th>پاس</th><th>جریان</th><th>ولتاژ</th><th>سرعت</th><th>حرارت</th><th>باد</th><th>احتمال</th><th>نتیجه آزمون</th></tr></thead>
          <tbody>
            {data.passes.map((row) => (
              <tr key={row.pass_id}>
                <td>{row.pass_id}</td>
                <td>{fa(row.current, 0)}</td>
                <td>{fa(row.voltage, 1)}</td>
                <td>{fa(row.speed, 0)}</td>
                <td>{fa(row.heat_input, 2)}</td>
                <td>{fa(row.wind, 1)}</td>
                <td><Pill band={row.band}>{pct(row.p_defect)}</Pill></td>
                <td>{row.defect ? row.defect_type_fa : "سالم"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function Optimizer() {
  const [catalog, setCatalog] = useState(null);
  const [form, setForm] = useState({ material: "SA-516-70", thickness: 22, process: "SMAW", position: "1G", joint: "V-groove", humidity: 48, wind: 0.6, welder_id: "" });
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api("/api/catalog").then(setCatalog).catch((err) => setError(err.message)); }, []);

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      const body = { ...form, thickness: Number(form.thickness), humidity: Number(form.humidity), wind: Number(form.wind), welder_id: form.welder_id || null };
      setResult(await api("/api/optimize", { method: "POST", body: JSON.stringify(body) }));
    } catch (err) {
      setError("پیشنهاد پارامتر ساخته نشد.");
    }
  }

  const set = (key) => (event) => setForm({ ...form, [key]: event.target.value });
  return (
    <>
      <div className="top"><div><h1>بهینه‌سازی پارامتر</h1><p className="lede">مقایسه دستورالعمل ثابت با پنجره کم‌ریسک همین جنس و ضخامت.</p></div></div>
      <form className="card form-grid" onSubmit={submit}>
        <label>جنس<select value={form.material} onChange={set("material")}>{(catalog?.materials || []).map((item) => <option key={item.id} value={item.id}>{item.id} — {item.fa}</option>)}</select></label>
        <label>فرآیند<select value={form.process} onChange={set("process")}>{(catalog?.processes || []).map((item) => <option key={item.id} value={item.id}>{item.fa}</option>)}</select></label>
        <label>ضخامت (میلی‌متر)<input type="number" value={form.thickness} onChange={set("thickness")} /></label>
        <label>موقعیت<select value={form.position} onChange={set("position")}>{(catalog?.positions || ["1G"]).map((item) => <option key={item}>{item}</option>)}</select></label>
        <label>رطوبت<input type="number" value={form.humidity} onChange={set("humidity")} /></label>
        <label>باد<input type="number" step="0.1" value={form.wind} onChange={set("wind")} /></label>
        <button className="primary" type="submit">پیشنهاد پارامتر</button>
      </form>
      {error ? <div className="error" style={{ marginTop: 12 }}>{error}</div> : null}
      {result ? (
        <>
          <div className="compare">
            <article className="card">
              <h3>دستورالعمل ثابت · {pct(result.nominal.p_defect)}</h3>
              <p>جریان {fa(result.nominal.current, 0)} · ولتاژ {fa(result.nominal.voltage, 1)} · سرعت {fa(result.nominal.speed, 0)}</p>
              <p>حرارت {fa(result.nominal.heat_input, 2)} · داخل پنجره: {result.nominal.in_envelope ? "بله" : "خیر"}</p>
            </article>
            <article className="card">
              <h3>پیشنهاد سامانه · {pct(result.best.p_defect)}</h3>
              <p>جریان {fa(result.best.current, 0)} · ولتاژ {fa(result.best.voltage, 1)} · سرعت {fa(result.best.speed, 0)}</p>
              <p>حرارت {fa(result.best.heat_input, 2)} · پیش‌گرم {fa(result.best.preheat, 0)}</p>
              <div style={{ marginTop: 10 }}><Bars items={result.best.bars} /></div>
            </article>
          </div>
          <ul className="rationale">{result.rationale.map((line) => <li key={line}>{line}</li>)}</ul>
        </>
      ) : null}
    </>
  );
}

function Rca() {
  const [defectType, setDefectType] = useState("lack_of_fusion");
  const [inWps, setInWps] = useState(true);
  const [data, setData] = useState(null);
  useEffect(() => {
    api(`/api/rca?defect_type=${defectType}&in_wps_only=${inWps}`).then(setData);
  }, [defectType, inWps]);
  return (
    <>
      <div className="top"><div><h1>علل ریشه‌ای</h1><p className="lede">مقایسه فراوانی عامل در نقص‌های همین نوع با پاس‌های سالم.</p></div></div>
      <div className="filters">
        <select value={defectType} onChange={(e) => setDefectType(e.target.value)}>
          <option value="lack_of_fusion">عدم ذوب</option>
          <option value="porosity">تخلخل</option>
          <option value="crack">ترک</option>
          <option value="lack_of_penetration">عدم نفوذ</option>
          <option value="undercut">بریدگی کناره</option>
          <option value="slag">سرباره</option>
        </select>
        <label className="checks"><input type="checkbox" checked={inWps} onChange={(e) => setInWps(e.target.checked)} />فقط پاس‌های داخل دستورالعمل</label>
      </div>
      <div className="scroll">
        <table>
          <thead><tr><th>عامل</th><th>ضریب فراوانی</th><th>تعداد نقص</th><th>اقدام</th></tr></thead>
          <tbody>
            {(data?.items || []).map((item) => (
              <tr key={item.id}>
                <td>{item.label}</td>
                <td>{fa(item.lift, 1)}</td>
                <td>{fa(item.support)}</td>
                <td>{item.action}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function Inspection() {
  const [budget, setBudget] = useState(0.4);
  const [data, setData] = useState(null);
  useEffect(() => {
    api(`/api/inspection?budget=${budget}`).then(setData);
  }, [budget]);
  const rows = useMemo(() => data?.items || [], [data]);
  return (
    <>
      <div className="top">
        <div>
          <h1>اولویت آزمون</h1>
          <p className="lede">رتبه = احتمال نقص × پیامد فشار، خدمت و دسته درز.</p>
        </div>
      </div>
      <div className="filters">
        <label>بودجه آزمون {pct(budget)}
          <input type="range" min="0.15" max="0.7" step="0.05" value={budget} onChange={(e) => setBudget(Number(e.target.value))} />
        </label>
      </div>
      {data ? (
        <div className="grid kpis">
          <article className="card"><div className="label">درز انتخاب‌شده</div><strong>{fa(data.selected)}</strong><em>از {fa(data.seams)}</em></article>
          <article className="card"><div className="label">بازیابی نقص</div><strong>{pct(data.recall)}</strong></article>
          <article className="card"><div className="label">انتخاب یکنواخت</div><strong>{pct(data.random_recall)}</strong></article>
          <article className="card"><div className="label">بازیابی وزن‌شده</div><strong>{pct(data.weighted_capture)}</strong></article>
        </div>
      ) : null}
      <div className="scroll" style={{ marginTop: 14 }}>
        <table>
          <thead><tr><th>رتبه</th><th>درز</th><th>تجهیز</th><th>احتمال</th><th>روش</th><th>نتیجه واقعی</th></tr></thead>
          <tbody>
            {rows.slice(0, 40).map((item) => (
              <tr key={item.seam_id}>
                <td>{fa(item.rank)}</td>
                <td>{item.seam_id}</td>
                <td>{item.equipment_tag}</td>
                <td><Pill band={item.band}>{pct(item.p_defect)}</Pill></td>
                <td>{item.method}</td>
                <td>{item.seam_defect ? (item.defect_types_fa || []).join("، ") : "سالم"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function Welders() {
  const [items, setItems] = useState([]);
  useEffect(() => { api("/api/welders").then((res) => setItems(res.items)); }, []);
  return (
    <>
      <div className="top"><h1>جوشکاران</h1></div>
      <div className="scroll">
        <table>
          <thead><tr><th>کد</th><th>مهارت ثبت‌شده</th><th>پاس</th><th>نرخ نقص مشاهده‌شده</th><th>میانگین احتمال در ارزیابی</th><th>پاس 6G</th></tr></thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.id}</td>
                <td>{fa(item.skill, 2)}</td>
                <td>{fa(item.passes)}</td>
                <td>{pct(item.defect_rate)}</td>
                <td>{pct(item.test_p)}</td>
                <td>{fa(item.position_6g)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function Evidence() {
  const [data, setData] = useState(null);
  useEffect(() => { api("/api/evidence").then(setData); }, []);
  if (!data) return <p>در حال خواندن شواهد…</p>;
  return (
    <>
      <div className="top">
        <div>
          <h1>شواهد سطح آمادگی فناوری ۵</h1>
          <p className="lede">دانه {fa(data.seed)} · {data.passed ? "همه دروازه‌ها پاس شد" : "برخی دروازه‌ها باز ماند"}</p>
        </div>
      </div>
      <div className="notice">{data.boundary}</div>
      <div className="scroll">
        <table>
          <thead><tr><th>معیار</th><th>مقدار</th><th>آستانه</th><th>نتیجه</th></tr></thead>
          <tbody>
            {Object.entries(data.gates).map(([key, gate]) => (
              <tr key={key}>
                <td>{GATE_FA[key] || key}</td>
                <td>{typeof gate.value === "number" ? fa(gate.value, 3) : gate.value ? "بله" : "خیر"}</td>
                <td>{gate.threshold == null ? "—" : fa(gate.threshold, 2)}</td>
                <td><Pill band={gate.passed ? "low" : "critical"}>{gate.passed ? "پاس" : "رد"}</Pill></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

export default function App() {
  const [session, setSession] = useState(getSession());
  const [view, setView] = useState("overview");
  const [seamId, setSeamId] = useState(null);

  useEffect(() => {
    const leave = () => setSession(null);
    window.addEventListener("wdqp-logout", leave);
    return () => window.removeEventListener("wdqp-logout", leave);
  }, []);

  if (!session) return <Login onDone={setSession} />;

  function openSeam(id) {
    setSeamId(id);
    setView("seam");
  }

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">
          <strong>WDQP</strong>
          <small>نفت و گاز سرو</small>
        </div>
        <nav>
          {VIEWS.map(([id, label]) => (
            <button key={id} className={view === id ? "active" : ""} onClick={() => setView(id)}>{label}</button>
          ))}
        </nav>
        <div className="role">
          <span>{session.role}</span>
          <button className="ghost" onClick={() => { clearSession(); setSession(null); }}>خروج</button>
        </div>
      </aside>
      <main className="main">
        {view === "overview" ? <Overview onOpen={openSeam} /> : null}
        {view === "seams" ? <Seams onOpen={openSeam} /> : null}
        {view === "seam" ? <SeamDetail seamId={seamId} onBack={() => setView("seams")} /> : null}
        {view === "optimize" ? <Optimizer /> : null}
        {view === "rca" ? <Rca /> : null}
        {view === "inspection" ? <Inspection /> : null}
        {view === "welders" ? <Welders /> : null}
        {view === "evidence" ? <Evidence /> : null}
      </main>
    </div>
  );
}
