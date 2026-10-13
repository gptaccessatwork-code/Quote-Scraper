"""Suite styling using the System Matcher / Delta BOM palette and controls."""

APP_CSS = r'''
:root {
  --bg: #081116; --surface: #0d191f; --panel: #111e24;
  --border: #29404a; --muted: #8faab5; --text: #f4f7f6;
  --green: #65d5a7; --lime: #6fc926; --amber: #f5b85b;
}
body, .q-page { background: var(--bg); color: var(--text); font-family: Inter, "Segoe UI", sans-serif; }
.nicegui-content { padding: 0 !important; }
.app-shell { min-height: 100vh; background: var(--bg); }
.topbar { min-height: 74px; padding: 14px 30px; background: var(--surface); border-bottom: 1px solid var(--border); }
.logo-mark { width: 40px; height: 40px; border-radius: 10px; background: #153b30; color: var(--lime); }
.brand-title { color: #fff; font-size: 16px; font-weight: 700; }
.brand-sub { color: var(--muted); font-size: 11px; }
.statusbar { min-height: 38px; padding: 10px 28px; background: var(--surface); border-top: 1px solid var(--border); color: var(--muted); font-size: 11px; }
.page-wrap { width: min(1060px, calc(100% - 56px)); margin: 0 auto; padding: 42px 0 36px; }
.eyebrow { color: #55b993; font-size: 11px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }
.page-title { color: #f7faf8; font-size: 36px; font-weight: 400; letter-spacing: -.035em; line-height: 1.15; }
.subtitle, .muted { color: var(--muted); font-size: 14px; }
.field-label { color: #e5efec; font-size: 12px; font-weight: 650; }
.panel { width: 100%; padding: 24px; background: var(--panel); border: 1px solid var(--border); border-radius: 14px; box-shadow: none; }
.amat-input .q-field__control { min-height: 54px; padding: 0 16px; background: #09151a; border-radius: 9px; }
.amat-input input { color: #f5f8f7 !important; }
.amat-input .q-field__label { color: #91a8b1 !important; }
.primary-btn { background: var(--lime) !important; color: #07120d !important; border-radius: 9px; font-weight: 750; min-height: 46px; }
.secondary-btn { background: #122129 !important; color: #eaf2ef !important; border: 1px solid #34515c; border-radius: 9px; min-height: 46px; }
.status-pill { border-radius: 999px; padding: 4px 9px; font-size: 11px; font-weight: 700; color: #74e7bb; background: rgba(101,213,167,.11); border: 1px solid rgba(101,213,167,.38); }
.warning { color: #ffd17e; white-space: pre-wrap; overflow-wrap: anywhere; }
.result-grid { display: grid; grid-template-columns: 1fr .6fr 1.5fr; gap: 24px; width: 100%; }
.result-value { font-size: 19px; color: var(--green); overflow-wrap: anywhere; white-space: pre-wrap; }
.notes { white-space: pre-wrap; overflow-wrap: anywhere; }
.empty-state { min-height: 230px; justify-content: center; align-items: center; text-align: center; }
.search-row { display: flex; align-items: center; gap: 12px; width: 100%; }
.search-input { flex: 1; min-width: 0; }
@media (max-width: 650px) {
  .page-wrap { width: calc(100% - 28px); padding-top: 28px; }
  .topbar { padding: 14px; }
  .desktop-only { display: none !important; }
  .search-row { flex-direction: column; align-items: stretch; }
  .result-grid { grid-template-columns: 1fr; }
  .page-title { font-size: 30px; }
  .panel { padding: 18px; }
}
'''
