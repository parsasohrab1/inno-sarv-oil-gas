const TOKEN_KEY = "cmai_token";

export function getSession() {
  const raw = localStorage.getItem(TOKEN_KEY);
  if (!raw) return null;
  try {
    const session = JSON.parse(raw);
    if (session?.saved_at && session?.expires_in &&
        Date.now() >= session.saved_at + session.expires_in * 1000) {
      localStorage.removeItem(TOKEN_KEY);
      return null;
    }
    return session;
  } catch {
    localStorage.removeItem(TOKEN_KEY);
    return null;
  }
}

export function saveSession(session) {
  localStorage.setItem(TOKEN_KEY, JSON.stringify({ ...session, saved_at: Date.now() }));
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
}

const API_ERRORS_FA = {
  auth: "دسترسی معتبر نیست؛ دوباره وارد شوید.",
  account_not_configured: "این حساب کاربری هنوز در تنظیمات امن سرور فعال نشده است.",
  charge: "شارژ موردنظر پیدا نشد.",
};

export async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body) headers["Content-Type"] = "application/json";
  const session = getSession();
  if (session?.token) headers.Authorization = `Bearer ${session.token}`;
  const response = await fetch(path, { ...options, headers });
  if (response.status === 401) {
    clearSession();
    window.dispatchEvent(new Event("cmai-logout"));
    const error = new Error("نشست تمام شد. دوباره وارد شوید.");
    error.status = 401;
    throw error;
  }
  if (!response.ok) {
    const raw = await response.text();
    let detail = "";
    try { detail = JSON.parse(raw).detail || ""; } catch { detail = ""; }
    throw new Error(API_ERRORS_FA[detail] || "درخواست انجام نشد. وضعیت سرویس و داده‌ها را بررسی کنید.");
  }
  return response.json();
}

export function fa(value, digits = 0) {
  if (value == null || Number.isNaN(Number(value))) return "—";
  return new Intl.NumberFormat("fa-IR", {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  }).format(Number(value));
}

export function pct(value) {
  if (value == null || Number.isNaN(Number(value))) return "—";
  return `${fa(Number(value) * 100, 0)}٪`;
}
