const HIDDEN_NOTIFY = ["notify", "send_message", "persistent_notification"];
const PERMS = ["admin", "log", "history", "meds", "reminders", "alerts"];
const OTHER = "__other__";
const PAGE = 40;
const LANGUAGES = ["de", "en", "es", "fr", "it", "pt"];
const DEFAULT_LANGUAGE = "en";
const UNITS = ["mg", "g", "mcg", "ml", "drops", "tablets", "capsules", "sachets", "puffs", "suppositories", "patches", "ampoules", "sprays", "iu"];
const MED_COLORS = ["#D7386E", "#DB676A", "#7D7A1A", "#A0C30B", "#7A960B", "#576A2F", "#94A869", "#3A8717", "#22B863", "#7DC59B", "#27704B", "#409B7E", "#57C7BB", "#22B0C4", "#1897C0", "#6CBFF2", "#387CB2", "#759FF8", "#52609A", "#456BF5", "#897CEF", "#C2ABEA", "#896BA3", "#8240C7", "#E870F6", "#8D4994", "#C538BC", "#BB769F", "#FE349D", "#954B6A"];
const PERSON_COLORS = ["#23705D", "#7A4E9E", "#B4572E", "#2F6DA8", "#A23E63", "#6B7A1F", "#8A5A1C", "#2E7F86"];
const I18N_BASE = new URL("./i18n/", import.meta.url);
const URL_VERSION = (new URL(import.meta.url).searchParams.get("v") || "").split("-")[0];

const STYLE = `
  :host {
    --paper: #F3F6F5;
    --surface: #FFFFFF;
    --sunk: #EAF0EE;
    --ink: #1D2B2A;
    --muted: #5F6F6C;
    --line: #DCE4E2;
    --primary: #23705D;
    --primary-ink: #FFFFFF;
    --primary-soft: #E2F0EB;
    --amber: #9A5B0C;
    --amber-soft: #FBEFDD;
    --danger: #B3261E;
    --focus: #2F6DA8;
    --radius-lg: 20px;
    --radius-md: 14px;
    --font: "Segoe UI Variable Text", "SF Pro Text", -apple-system, system-ui, Roboto, "Helvetica Neue", sans-serif;
    display: block;
    min-height: 100vh;
    background: var(--paper);
    color: var(--ink);
    font-family: var(--font);
    font-size: 16px;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }
  :host(.dark) {
    --paper: #111816;
    --surface: #18211F;
    --sunk: #202B28;
    --ink: #E6EEEB;
    --muted: #9AABA6;
    --line: #2B3734;
    --primary: #5DB89D;
    --primary-ink: #0C1A15;
    --primary-soft: #1C352E;
    --amber: #E8A84E;
    --amber-soft: #382A16;
    --danger: #F2867D;
    --focus: #8AB8E8;
  }
  * { box-sizing: border-box; }
  [hidden] { display: none !important; }
  button, input, select { font: inherit; color: inherit; }
  :focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }

  .bar {
    position: sticky; top: 0; z-index: 3;
    background: var(--paper);
    border-bottom: 1px solid var(--line);
  }
  .bar-inner { max-width: 1180px; margin: 0 auto; display: flex; align-items: center; gap: 4px; padding: 6px 12px 0; }
  .brand { display: flex; align-items: center; gap: 10px; flex: 1; min-width: 0; padding: 8px 4px; }
  .brand svg { width: 28px; height: 28px; color: var(--primary); flex: none; }
  .brand span { font-size: 21px; font-weight: 650; letter-spacing: -0.01em; }
  .icon-btn { background: none; border: 0; width: 44px; height: 44px; border-radius: 12px; cursor: pointer; color: var(--muted); display: grid; place-items: center; }
  .icon-btn:hover { background: var(--sunk); color: var(--ink); }
  .icon-btn svg { width: 24px; height: 24px; fill: currentColor; }
  nav { max-width: 1180px; margin: 0 auto; display: flex; gap: 4px; padding: 0 12px; overflow-x: auto; scrollbar-width: none; }
  nav button {
    background: none; border: 0; cursor: pointer; white-space: nowrap;
    padding: 12px 14px 13px; font-size: 15px; font-weight: 550; color: var(--muted);
    border-bottom: 3px solid transparent;
  }
  @media (max-width: 520px) { nav { gap: 0; padding: 0 4px; } nav button { flex: 1 0 auto; padding: 12px 8px 13px; font-size: 14px; } }
  nav button[aria-selected="true"] { color: var(--ink); border-bottom-color: var(--primary); }

  main { max-width: 1180px; margin: 0 auto; padding: 20px 16px 120px; }
  section[hidden] { display: none !important; }

  .split { display: grid; gap: 20px; align-items: start; }
  @media (min-width: 760px) {
    .split { grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 28px; }
    .split.even { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
    .sticky { position: sticky; top: 116px; }
    main { padding-bottom: 48px; }
  }
  .settings-grid { display: grid; gap: 20px; }
  @media (min-width: 760px) { .settings-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: start; } }

  .panel { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 20px; }
  .panel + .panel { margin-top: 20px; }
  .split > .panel + .panel { margin-top: 0; }
  h2 { font-size: 17px; font-weight: 650; margin: 0 0 14px; letter-spacing: -0.005em; }
  .panel-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
  .panel-head h2 { margin: 0; }

  .step { padding: 4px 0 18px; }
  .step + .step { border-top: 1px solid var(--line); padding-top: 18px; }
  .step-label { display: block; font-size: 14px; font-weight: 600; color: var(--muted); margin-bottom: 10px; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .chip {
    display: inline-flex; align-items: center; gap: 8px;
    min-height: 44px; padding: 0 16px; border-radius: 999px; cursor: pointer;
    background: var(--sunk); border: 1px solid transparent; font-size: 16px; font-weight: 500;
  }
  .chip:hover { border-color: var(--line); }
  .chip[aria-pressed="true"] { background: var(--primary); color: var(--primary-ink); }
  .chip.person { padding-left: 6px; }
  .chip.ghost { background: none; border: 1px dashed var(--line); color: var(--muted); }
  .chip.small { min-height: 36px; padding: 0 12px; font-size: 15px; }
  .avatar {
    width: 32px; height: 32px; border-radius: 50%; flex: none;
    display: grid; place-items: center; font-size: 13px; font-weight: 700; color: #fff;
    background: var(--c, var(--primary));
  }
  .chip[aria-pressed="true"] .avatar { box-shadow: 0 0 0 2px var(--primary-ink); }
  .avatar.sm { width: 22px; height: 22px; font-size: 11px; }
  .storage-banner p { margin: 6px 0 0; font-weight: 400; }
  .no-access { max-width: 440px; margin: 15vh auto 0; padding: 24px; text-align: center; color: var(--ink); }
  .no-access h1 { font-size: 24px; margin: 16px 0 8px; }
  .no-access p { color: var(--muted); line-height: 1.5; margin: 0; }
  .update-banner { margin: 0 0 16px; padding: 12px 16px; border-radius: 12px; background: var(--amber-soft); color: var(--amber); font-weight: 600; font-size: 15px; line-height: 1.4; }
  .avatar.xl { width: 72px; height: 72px; font-size: 26px; }
  .pic { background-size: cover !important; background-position: center !important; background-repeat: no-repeat !important; }
  .person-edit { display: grid; gap: 12px; padding: 4px 0 12px; }
  .photo-row { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
  .photo-actions { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
  .photo-actions .btn { min-height: 42px; font-size: 15px; padding: 0 16px; }
  .name-field { display: grid; gap: 6px; font-size: 14px; font-weight: 600; color: var(--muted); padding: 4px 0 8px; }
  .dialog.crop { width: min(420px, 100%); display: grid; gap: 12px; }
  .dialog.crop h2 { margin: 0; }
  #cropCanvas { width: 100%; aspect-ratio: 1; border-radius: 14px; touch-action: none; cursor: grab; background: #000; }
  .crop-zoom { display: grid; grid-template-columns: auto 1fr; align-items: center; gap: 12px; font-size: 14px; font-weight: 600; color: var(--muted); }
  .crop-zoom input { width: 100%; accent-color: var(--primary); }
  .crop-hint { margin: 0; font-size: 13px; color: var(--muted); }

  .field { display: block; width: 100%; min-height: 48px; padding: 10px 14px; border-radius: 12px; background: var(--sunk); border: 1px solid transparent; font-size: 17px; -webkit-appearance: none; appearance: none; }
  .field:focus { border-color: var(--primary); outline: none; }
  select.field {
    padding-right: 38px;
    background-image: linear-gradient(45deg, transparent 50%, var(--muted) 50%), linear-gradient(135deg, var(--muted) 50%, transparent 50%);
    background-position: calc(100% - 20px) 52%, calc(100% - 14px) 52%;
    background-size: 6px 6px; background-repeat: no-repeat;
  }
  .new-name { margin-top: 10px; max-width: 360px; }
  .hint { font-size: 14px; color: var(--muted); margin-top: 10px; }
  .field::placeholder { color: var(--muted); opacity: .5; font-weight: 400; }
  .hint.warn { color: var(--amber); }
  .dose-row { display: flex; gap: 10px; align-items: stretch; flex-wrap: wrap; }
  .dose-row .amount { width: auto; flex: 1 1 80px; min-width: 80px; max-width: 140px; font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; }
  .dose-row select { width: auto; min-width: 150px; flex: 0 0 auto; }
  .recent { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 12px; }
  .recent span { font-size: 14px; color: var(--muted); margin-right: 2px; }

  .when-btn { display: inline-flex; align-items: center; gap: 10px; min-height: 44px; padding: 0 16px; border-radius: 12px; background: var(--sunk); border: 0; cursor: pointer; font-size: 17px; font-weight: 550; }
  .when-btn small { color: var(--primary); font-size: 14px; font-weight: 600; }
  .when-edit { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; align-items: center; }
  .when-edit .field { width: auto; flex: 1 1 150px; }
  .link { background: none; border: 0; padding: 6px 2px; min-height: 40px; color: var(--primary); font-weight: 600; font-size: 15px; cursor: pointer; }
  .link.danger { color: var(--danger); }
  .pill-btn { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; flex: none; border: 1px solid var(--line); background: var(--surface); color: var(--primary);
    border-radius: 999px; min-height: 36px; padding: 4px 13px 4px 11px; font: inherit; font-size: 14px; font-weight: 600; line-height: 1.2; cursor: pointer; }
  .pill-btn svg, .ibtn svg { width: 17px; height: 17px; flex: none; }
  .pill-btn:hover, .ibtn:hover { background: var(--sunk); }
  .pill-btn.danger, .ibtn.danger { color: var(--danger); border-color: color-mix(in srgb, var(--danger) 35%, transparent); background: color-mix(in srgb, var(--danger) 7%, var(--surface)); }
  .pill-btn.danger:hover, .ibtn.danger:hover { background: color-mix(in srgb, var(--danger) 14%, var(--surface)); }
  .ibtn { width: 36px; height: 36px; flex: none; display: inline-grid; place-items: center; padding: 0; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); color: var(--primary); cursor: pointer; }

  .ticket {
    margin-top: 6px; border-radius: var(--radius-md);
    background: var(--primary-soft); padding: 18px;
    display: grid; gap: 14px;
  }
  .ticket .sentence { font-size: 22px; line-height: 1.25; font-weight: 600; letter-spacing: -0.012em; }
  .ticket .sentence .soft { color: var(--muted); font-weight: 500; }
  .ticket .notice { font-size: 14px; color: var(--amber); background: var(--amber-soft); border-radius: 10px; padding: 10px 12px; }
  .ticket .notice:empty { display: none; }
  .save-row { display: grid; gap: 8px; }
  .save-row .btn { line-height: 1.15; }
  .save-row #cancelEdit { display: none; background: var(--surface); }
  .is-editing .save-row #cancelEdit { display: block; }
  @media (min-width: 760px) {
    .is-editing .save-row { grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: stretch; }
    .is-editing .save-row #cancelEdit { order: -1; }
    .is-editing .save-row .btn { min-height: 54px; height: 100%; }
  }
  .sheet .is-editing .editing-bar { display: none; }
  .btn {
    min-height: 54px; border: 0; border-radius: 14px; cursor: pointer;
    padding: 0 22px; font-size: 18px; font-weight: 650;
    background: var(--primary); color: var(--primary-ink);
  }
  .btn:disabled { opacity: .55; cursor: default; }
  .btn.quiet { background: var(--sunk); color: var(--ink); font-weight: 600; font-size: 16px; min-height: 46px; }
  .btn.danger { background: var(--danger); color: #fff; }
  .btn.danger-text { color: var(--danger); }
  .editing-bar { display: none; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; margin: -4px 0 16px; padding: 12px 12px 12px 16px; border-radius: 14px; background: var(--sunk); color: var(--ink); font-weight: 600; font-size: 15px; line-height: 1.35; }
  .is-editing .editing-bar { display: flex; }
  .editing-bar #editingText { flex: 1 1 200px; }
  .bar-actions { display: flex; gap: 8px; flex: 1 1 auto; justify-content: flex-end; }
  .bar-actions .btn { min-height: 40px; padding: 0 14px; font-size: 15px; border-radius: 10px; white-space: nowrap; }
  .bar-actions .btn.quiet { background: var(--surface); }
  @media (max-width: 480px) { .bar-actions { flex-basis: 100%; } .bar-actions .btn { flex: 1 1 0; } }

  @media (max-width: 759px) {
    .ticket-dock { position: sticky; bottom: 0; z-index: 2; padding: 12px 0 calc(12px + env(safe-area-inset-bottom)); margin: 0 -20px -20px; background: var(--surface); border-radius: 0 0 var(--radius-lg) var(--radius-lg); }
    .ticket-dock .ticket { margin: 0 12px; }
    .ticket .sentence { font-size: 19px; }
  }

  .day-head { font-size: 14px; font-weight: 650; color: var(--muted); margin: 22px 0 6px; }
  .day-head:first-child { margin-top: 0; }
  .dose { display: grid; grid-template-columns: 58px 1fr auto; gap: 4px 12px; align-items: center; padding: 12px 0; border-bottom: 1px solid var(--line); }
  .dose:last-child { border-bottom: 0; }
  .dose .t { font-size: 19px; font-weight: 650; font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }
  .dose .what { min-width: 0; }
  .dose .what .name { overflow-wrap: anywhere; }
  .dose .what strong { font-weight: 600; }
  .dose .what .amount { color: var(--muted); font-weight: 500; }
  .dose .who { display: flex; align-items: center; gap: 8px; font-size: 14px; color: var(--muted); margin-top: 3px; flex-wrap: wrap; }
  .dose .actions { display: flex; gap: 8px; align-items: center; }
  .dose .note { font-size: 14px; color: var(--ink); margin-top: 4px; overflow-wrap: anywhere; }
  .dose.skipped .what strong { color: var(--muted); font-weight: 500; text-decoration: line-through; text-decoration-thickness: 1px; }
  .dose.skipped .t { color: var(--muted); }
  .tag { display: inline-block; font-size: 12px; font-weight: 650; padding: 2px 8px; border-radius: 999px; background: var(--amber-soft); color: var(--amber); margin-left: 6px; vertical-align: 2px; text-decoration: none; }
  .compact .dose { grid-template-columns: 58px 1fr auto; }
  @media (max-width: 599px) {
    .compact .dose { grid-template-columns: 58px 1fr; }
    .compact .dose .actions { grid-column: 2; margin-top: 4px; }
  }
  .empty { color: var(--muted); padding: 8px 0; }
  .upcoming { display: grid; grid-template-columns: 58px 1fr; gap: 4px 12px; padding: 10px 0; border-bottom: 1px solid var(--line); align-items: center; }
  .upcoming:last-child { border-bottom: 0; }
  .upcoming .t { font-weight: 650; font-variant-numeric: tabular-nums; }
  .upcoming .d { font-size: 13px; color: var(--muted); }

  .filters { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
  .filters.stacked { flex-direction: column; align-items: flex-start; }
  .hist-filters { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; margin-bottom: 16px; }
  .hist-filters label { display: grid; gap: 4px; font-size: 13px; font-weight: 600; color: var(--muted); min-width: 0; }
  .hist-filters .field { min-height: 44px; font-size: 16px; }
  .side-label { display: block; font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 6px; }
  .hist-layout { display: grid; gap: 20px; align-items: start; }
  .hist-main { min-width: 0; }
  .hist-layout > .panel { margin: 0; }
  .hist-head { flex-wrap: wrap; gap: 10px; }
  .hist-tools { display: flex; gap: 8px; align-items: center; margin-left: auto; }
  .ico { width: 18px; height: 18px; flex: none; }
  .tool-btn { display: inline-flex; align-items: center; gap: 6px; min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-size: 15px; font-weight: 600; cursor: pointer; }
  .tool-btn .badge { min-width: 20px; height: 20px; padding: 0 6px; border-radius: 999px; background: var(--primary); color: var(--primary-ink); font-size: 12px; display: inline-flex; align-items: center; justify-content: center; }
  .tool-btn .badge[hidden] { display: none; }
  .menu-wrap { position: relative; }
  .pop-menu { position: absolute; right: 0; top: calc(100% + 6px); z-index: 6; min-width: 210px; padding: 6px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 10px 30px rgba(0, 0, 0, .14); display: grid; }
  .pop-menu[hidden] { display: none; }
  .pop-menu button { display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 0 12px; border: 0; border-radius: 10px; background: none; color: var(--ink); font-size: 15px; text-align: left; cursor: pointer; }
  .pop-menu button:hover, .pop-menu button:focus-visible { background: var(--sunk); }
  .hist-count { display: flex; justify-content: space-between; align-items: center; gap: 12px; font-size: 14px; color: var(--muted); margin-bottom: 8px; }
  .h-headrow { display: none; }
  .h-row { display: grid; grid-template-columns: 52px minmax(0, 1fr) 20px; grid-template-areas: "t med chev" ". who chev" ". gap chev" ". note chev"; gap: 3px 12px; align-items: center; width: 100%; padding: 12px 0; border: 0; border-bottom: 1px solid var(--line); background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
  .h-row:last-child { border-bottom: 0; }
  .h-row .h-t { grid-area: t; font-size: 17px; font-weight: 650; font-variant-numeric: tabular-nums; }
  .h-row .h-med { grid-area: med; font-size: 16px; overflow-wrap: anywhere; }
  .h-row .h-med strong { font-weight: 600; }
  .h-row .amount { color: var(--muted); font-weight: 500; white-space: nowrap; }
  .h-row .h-who { grid-area: who; display: flex; align-items: center; gap: 6px; font-size: 14px; color: var(--muted); min-width: 0; }
  .h-row .h-gap { grid-area: gap; font-size: 13px; color: var(--muted); display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; }
  .h-row .h-gap b { color: var(--ink); font-weight: 600; }
  .h-row .h-gap.empty { display: none; }
  .h-row .h-gap .g-short { display: none; }
  .h-row .h-gap.short, .h-row .h-gap.short b, .short-text { color: var(--amber); }
  .tip { position: fixed; z-index: 50; pointer-events: none; max-width: 260px; padding: 5px 9px; border-radius: 6px; background: var(--ink); color: var(--surface); font-size: 13px; line-height: 1.35; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2); }
  .gap-pill { display: inline-flex; align-items: center; justify-content: center; text-align: center; white-space: nowrap; line-height: 1.4; font-size: 12px; font-weight: 600; padding: 1px 8px; border-radius: 999px; background: var(--amber-soft); color: var(--amber); }
  .h-row .h-note { grid-area: note; font-size: 14px; font-style: italic; color: var(--muted); overflow-wrap: anywhere; }
  .h-row .h-note:empty { display: none; }
  .h-row .h-chev { grid-area: chev; color: var(--muted); display: flex; }
  .h-row.skipped .h-t { color: var(--muted); }
  .h-row.skipped .h-med strong { color: var(--muted); font-weight: 500; }
  .h-row[aria-current="true"] { background: var(--primary-soft); }
  .h-row:focus-visible { outline: 2px solid var(--primary); outline-offset: -2px; }
  @media (min-width: 760px) {
    .h-headrow, .h-row { grid-template-columns: 60px minmax(0, 1.4fr) minmax(0, 1fr) minmax(112px, 0.9fr) minmax(0, 1.6fr) 20px; grid-template-areas: "t med who gap note chev"; }
    #history .day-head:first-child { margin-top: 16px; }
    .h-row .h-gap { font-size: 15px; color: var(--ink); }
    .h-row .h-gap b { font-weight: 500; }
    .h-row .h-gap .g-long { display: none; }
    .h-row .h-gap .g-short { display: inline; }
    .h-row .h-gap.first { color: var(--muted); }
    .h-row .h-gap.empty { display: block; }
    .h-headrow { display: grid; gap: 12px; padding: 0 10px 8px; font-size: 13px; font-weight: 600; color: var(--muted); border-bottom: 1px solid var(--line); }
    .h-row { padding: 12px 10px; gap: 12px; }
    .h-row .h-note:empty { display: block; }
    .h-row .h-note { font-style: normal; }
  }
  .kv { display: flex; justify-content: space-between; gap: 16px; padding: 11px 0; border-top: 1px solid var(--line); font-size: 15px; }
  .kv > span:first-child { color: var(--muted); flex: none; }
  .kv > span:last-child { text-align: right; overflow-wrap: anywhere; display: flex; align-items: center; gap: 6px; justify-content: flex-end; }
  .detail-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 16px; }
  .detail-actions .btn { min-height: 48px; font-size: 16px; }
  .detail-empty { color: var(--muted); font-size: 15px; padding: 4px 0; }
  .pane-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 12px; }
  .pane-head h2 { margin: 0; }
  .pane-foot { display: grid; gap: 8px; }
  .hist-scrim[hidden] { display: none; }
  :host(.on-history) main, :host(.on-history) .bar-inner, :host(.on-history) nav { max-width: 1480px; }
  @media (min-width: 1000px) {
    .hist-layout { grid-template-columns: 230px minmax(0, 1fr) 290px; }
    .hist-pane { position: sticky; top: 12px; }
    .hist-pane .pane-close, .hist-pane .pane-only, .hist-tools #openFilters, .hist-main .filters.quick { display: none; }
    .hist-scrim { display: none; }
  }
  @media (max-width: 999px) {
    .side-people { display: none; }
    .hist-pane { position: fixed; left: 0; right: 0; bottom: 0; z-index: 10; max-height: 88vh; max-height: 88dvh; overflow-y: auto; overscroll-behavior: contain; border-radius: 24px 24px 0 0; padding-bottom: calc(20px + env(safe-area-inset-bottom)); margin: 0 auto; max-width: 640px; }
    .hist-pane:not(.open) { display: none; }
    .hist-scrim { position: fixed; inset: 0; z-index: 9; background: rgba(8, 12, 16, .5); }
  }
  .more { display: block; margin: 14px auto 0; }

  .rem-actions { grid-column: 2; display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-start; }
  @media (max-width: 420px) {
    .rem-actions { grid-column: 1 / -1; }
    .rem-actions .pill-btn { font-size: 13px; padding: 4px 11px 4px 9px; gap: 5px; }
  }
  #remPanel { scroll-margin-top: 72px; }
  .rem { display: grid; grid-template-columns: auto 1fr; gap: 8px 14px; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--line); }
  .rem:last-child { border-bottom: 0; }
  .rem.off .rem-body { opacity: .5; }
  .rem-body strong { font-weight: 600; }
  .rem-body .sub { display: block; font-size: 14px; color: var(--muted); }
  .switch { position: relative; width: 48px; height: 28px; flex: none; }
  .switch input { position: absolute; inset: 0; opacity: 0; margin: 0; cursor: pointer; }
  .switch span { position: absolute; inset: 0; border-radius: 999px; background: var(--line); transition: background .15s; pointer-events: none; }
  .switch span::after { content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; transition: transform .15s; box-shadow: 0 1px 2px rgba(0,0,0,.25); }
  .switch input:checked + span { background: var(--primary); }
  .switch input:checked + span::after { transform: translateX(20px); }
  .switch input:focus-visible + span { outline: 3px solid var(--focus); outline-offset: 2px; }
  .form-grid { display: grid; gap: 14px; }
  .form-grid label { display: grid; gap: 6px; font-size: 14px; font-weight: 600; color: var(--muted); }
  .field-help { display: grid; gap: 6px; }
  .add-med { display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px; margin: 0 0 14px; padding: 0 0 16px; border-bottom: 1px solid var(--line); }
  .add-med .med-limits { padding: 0; }
  .add-med .btn { justify-self: end; min-width: 140px; }
  .field-help .bubble { margin: 0; }
  .form-grid .two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }

  .seg { display: inline-flex; flex-wrap: wrap; gap: 4px; padding: 4px; border-radius: 14px; background: var(--sunk); }
  .seg button { border: 0; background: none; border-radius: 10px; min-height: 40px; padding: 0 14px; cursor: pointer; font-weight: 550; color: var(--muted); }
  .seg button[aria-pressed="true"] { background: var(--surface); color: var(--ink); box-shadow: 0 1px 2px rgba(0,0,0,.12); }
  .check { display: flex; align-items: center; gap: 12px; padding: 10px 0; cursor: pointer; }
  .check input { width: 22px; height: 22px; accent-color: var(--primary); flex: none; margin: 0; }
  .check .sub { font-size: 13px; color: var(--muted); display: block; }
  .row-item { display: flex; align-items: center; gap: 12px; padding: 12px 0; border-bottom: 1px solid var(--line); }
  .row-item:last-child { border-bottom: 0; }
  .row-item .grow { flex: 1; min-width: 0; overflow-wrap: anywhere; font-weight: 550; }
  .rem-field { display: grid; gap: 8px; }
  .new-rem { display: none; }
  @media (max-width: 759px) {
    #remPanel:not(.open) { display: none; }
    #remPanel { scroll-margin-top: 112px; }
    .new-rem { display: block; position: sticky; bottom: calc(80px + env(safe-area-inset-bottom)); z-index: 3; }
    .new-rem .cta { box-shadow: 0 8px 20px rgba(0,0,0,.18); }
    #remPanel.open ~ .new-rem { display: none; }
  }
  .mk { display: inline-block; width: 10px; height: 10px; border-radius: 3px; background: var(--mk); margin-right: 7px; vertical-align: 0.05em; flex: none; }
  .mk.lg { width: 14px; height: 14px; border-radius: 4px; margin-right: 10px; align-self: center; }
  .chip[aria-pressed="true"] .mk { box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.85); }
  .h-row.has-med { border-left: 3px solid var(--med); padding-left: 9px; }
  .color-field { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; margin-top: 12px; min-width: 0; }
  .swatches { display: grid; grid-template-columns: repeat(auto-fill, minmax(32px, 1fr)); gap: 8px; max-width: 460px; }
  .sw { position: relative; aspect-ratio: 1; border: 0; border-radius: 9px; background: var(--sw); cursor: pointer; padding: 0; }
  .sw[aria-checked="true"] { box-shadow: 0 0 0 2px var(--surface), 0 0 0 4px var(--ink); }
  .sw[aria-checked="true"]::before { content: ""; position: absolute; left: 50%; top: 50%; width: 10px; height: 6px; border-left: 2.5px solid #fff; border-bottom: 2.5px solid #fff; transform: translate(-50%, -70%) rotate(-45deg); }
  .sw.used::after { content: ""; position: absolute; inset: 0; border-radius: 9px; background: linear-gradient(to top right, transparent 45%, rgba(255, 255, 255, 0.95) 45%, rgba(255, 255, 255, 0.95) 55%, transparent 55%); }
  .sw[aria-disabled="true"] { cursor: not-allowed; }
  .color-preview { display: flex; align-items: center; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; font-weight: 600; max-width: 460px; }
  .color-preview .lbl { margin-left: auto; font-weight: 400; font-size: 13px; color: var(--muted); }
  .color-field .hint { margin: 0; font-size: 13px; }
  .notes-field { display: grid; gap: 6px; font-size: 14px; font-weight: 600; color: var(--muted); margin-top: 12px; }
  .notes-field textarea { resize: vertical; min-height: 64px; font: inherit; font-weight: 400; color: var(--ink); line-height: 1.4; }
  .posology { display: grid; gap: 8px; margin-top: 12px; }
  .pos-label { font-size: 14px; font-weight: 600; color: var(--muted); }
  .pos-row { display: grid; grid-template-columns: minmax(0, 1fr) 72px minmax(0, 0.9fr) 36px; gap: 6px; align-items: center; }
  .pos-row .num { text-align: center; }
  .med-extra { display: grid; gap: 0 16px; }
  @media (min-width: 900px) { .med-extra { grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); align-items: start; } }
  @media (max-width: 599px) {
    .pos-row { grid-template-columns: 76px minmax(0, 1fr) 36px; }
    .pos-row [data-pos-k="person"] { grid-column: 1 / -1; }
    .pos-row + .pos-row { padding-top: 8px; border-top: 1px solid var(--line); }
  }
  .icon-btn { width: 36px; height: 36px; display: grid; place-items: center; border: 0; background: none; color: var(--muted); border-radius: 10px; cursor: pointer; }
  .icon-btn:hover { background: var(--sunk); }
  .icon-btn svg, .pos-add svg, .med-note svg { width: 18px; height: 18px; flex: none; }
  .pos-add { display: inline-flex; align-items: center; gap: 6px; justify-self: start; }
  .med-note { display: flex; gap: 8px; align-items: flex-start; margin-top: 10px; padding: 8px 12px; border-radius: 12px; background: var(--primary-soft); color: var(--primary); font-size: 14px; line-height: 1.4; }
  .med-note[hidden] { display: none; }
  .med-note span { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .card-note { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .rem-label { font-size: 14px; font-weight: 600; color: var(--muted); }
  .rchips { display: flex; flex-wrap: wrap; gap: 6px; }
  .rchips button, .weekdays button { font: inherit; font-size: 14px; color: var(--ink); background: var(--surface); border: 1px solid var(--line); border-radius: 999px; min-height: 36px; padding: 4px 14px; cursor: pointer; }
  .rchips button[aria-pressed="true"], .weekdays button[aria-pressed="true"] { background: var(--primary-soft); border-color: var(--primary); color: var(--primary); font-weight: 600; }
  .weekdays { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 5px; }
  .weekdays button { border-radius: 10px; padding: 4px 0; text-transform: capitalize; }
  .rep-box { display: grid; gap: 10px; padding: 12px; border-radius: var(--radius-md); background: var(--sunk); }
  .rep-box[hidden], .rem-field[hidden] { display: none; }
  .form-grid .rep-box label.inline { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; font-weight: 500; color: var(--ink); font-size: 15px; }
  .rep-box .num { width: 76px; text-align: center; }
  .rep-box input[type="radio"] { accent-color: var(--primary); width: 18px; height: 18px; margin: 0; }
  .rep-box .field { background: var(--surface); border: 1px solid var(--line); }
  .rep-box select.field { width: auto; }
  .rep-box .hint { margin: 0; font-size: 13px; }
  .rem-preview { margin: 0; font-size: 13px; } grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .rem-end .hint { grid-column: 1 / -1; margin: -4px 0 0; font-size: 13px; color: var(--muted); }
  .rem-buttons { display: flex; gap: 10px; justify-content: flex-end; flex-wrap: wrap; }
  .rem-buttons .btn { flex: 1 1 160px; }
  #remPanel.editing { box-shadow: 0 0 0 2px var(--primary); }
  .rem.editing { background: var(--primary-soft); border-radius: 12px; padding-left: 10px; padding-right: 10px; }
  .med-limits { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; padding: 4px 0 8px; }
  .meds-panel { max-width: none; }
  :host(.np-admin) .need-admin, :host(.np-meds) .need-meds, :host(.np-reminders) .need-reminders,
  :host(.np-alerts) .need-alerts, :host(.np-notify) .need-notify,
  :host(.np-log) [data-open], :host(.np-log) [data-quick-p], :host(.np-log) [data-cagain], :host(.np-log) [data-cconfirm], :host(.np-log) .ha-cta,
  :host(.np-alerts) [data-skip-r], :host(.np-alerts) [data-skip], :host(.np-alerts) [data-unskip] { display: none !important; }
  .check.locked { opacity: .55; cursor: default; }
  .user-item { border-bottom: 1px solid var(--line); padding-bottom: 8px; }
  .user-item:last-child { border-bottom: 0; }
  .user-item .row-item { border-bottom: 0; }
  .user-item .grow { display: grid; gap: 2px; }
  .perm-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); column-gap: 12px; }
  @media (max-width: 560px) { :host(:not(.np-admin)) .sub-seg { grid-auto-flow: row; grid-template-columns: 1fr 1fr; } }
  .perm-grid .check { padding: 7px 0; }
  .set-menu, .set-back { display: none; }
  @media (max-width: 759px) {
    #tab-settings #setSeg { display: none; }
    #tab-settings.in-menu .set-menu { display: block; }
    #tab-settings.in-menu > [id^="sub-"] { display: none; }
    #tab-settings:not(.in-menu) .set-back { display: grid; gap: 4px; margin: 0 0 14px; }
    .set-menu { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-lg, 20px); padding: 4px 16px; }
    .set-menu button { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 68px; padding: 12px 0; border: 0; border-top: 1px solid var(--line); background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
    .set-menu button:first-child { border-top: 0; }
    .set-menu .grow { display: grid; gap: 2px; flex: 1; min-width: 0; }
    .set-menu .med-name { font-size: 17px; font-weight: 600; }
    .set-menu .sub { font-size: 14px; color: var(--muted); }
    .set-menu .ico { color: var(--muted); }
    .set-menu .menu-ico { width: 40px; height: 40px; border-radius: 12px; background: var(--primary-soft); color: var(--primary); display: flex; align-items: center; justify-content: center; flex: none; }
    .set-menu .menu-ico .ico { width: 22px; height: 22px; color: inherit; }
    .set-back .back-btn { display: inline-flex; align-items: center; gap: 2px; justify-self: start; padding: 6px 0; font-size: 15px; }
    .set-back .back-btn .ico { transform: scaleX(-1); }
    .set-back h2 { margin: 0; font-size: 22px; }
    #layoutSeg, #languageSeg, #accentSeg { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0; padding: 0; background: none; border-radius: 0; }
    #layoutSeg button, #languageSeg button, #accentSeg button { display: flex; align-items: center; justify-content: space-between; min-height: 50px; padding: 0 2px; border-radius: 0; border-top: 1px solid var(--line); background: none; box-shadow: none; color: var(--ink); font-size: 16px; font-weight: 500; text-align: left; }
    #layoutSeg button:first-child, #languageSeg button:first-child, #accentSeg button:first-child { border-top: 0; }
    #accentSeg button { justify-content: flex-start; gap: 12px; }
    #accentSeg button::after { margin-left: auto; }
    #layoutSeg button::after, #languageSeg button::after, #accentSeg button::after { content: ""; width: 20px; height: 20px; border-radius: 50%; border: 2px solid var(--line-strong, #b8bfc6); box-sizing: border-box; flex: none; }
    #layoutSeg button[aria-pressed="true"], #languageSeg button[aria-pressed="true"], #accentSeg button[aria-pressed="true"] { background: none; box-shadow: none; font-weight: 650; }
    #layoutSeg button[aria-pressed="true"]::after, #languageSeg button[aria-pressed="true"]::after, #accentSeg button[aria-pressed="true"]::after { border: 6px solid var(--primary); }
  }
  .sub-seg { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; width: 100%; max-width: 760px; margin: 0 0 14px; box-sizing: border-box; }
  .sub-seg button { flex: 1 1 0; min-width: 0; padding: 0 2px; font-size: clamp(13px, 3.7vw, 15px); letter-spacing: -0.01em; }
  .sub-seg button[aria-selected="true"] { background: var(--surface); color: var(--ink); box-shadow: 0 1px 2px rgba(0,0,0,.12); }
  .med-item { border-bottom: 1px solid var(--line); }
  .med-item:last-child { border-bottom: 0; }
  .med-item .row-item { border-bottom: 0; }
  .med-item.open { padding-bottom: 6px; }
  .med-head .grow { display: grid; gap: 2px; min-width: 0; }
  .med-name { font-weight: 600; overflow-wrap: anywhere; }
  .med-head .sub, .target .sub, .user-item .sub { display: block; font-size: 13px; color: var(--muted); font-weight: 400; }
  .target { display: grid; gap: 1px; }
  .med-actions { display: flex; gap: 18px; padding: 2px 0 8px; }
  #medSearch { width: 100%; margin: 0 0 6px; }
  .med-limits label { display: grid; gap: 4px; font-size: 13px; color: var(--muted); font-weight: 600; }
  .med-limits .field { min-height: 42px; font-size: 16px; }
  .med-limits.timing { grid-template-columns: 1fr; padding: 0; }
  .add-row { display: flex; gap: 10px; margin-top: 14px; }
  .add-row .field { flex: 1; }
  .prose { font-size: 14px; color: var(--muted); margin: 0 0 12px; }
  .prose strong { color: var(--ink); font-weight: 600; }

  .with-help { display: flex; align-items: center; gap: 8px; }
  .with-help > :first-child { margin-bottom: 0; }
  h2.with-help { margin-bottom: 14px; }
  .help {
    width: 22px; height: 22px; min-height: 0; padding: 0; flex: none; border-radius: 50%;
    border: 1.5px solid var(--muted); background: none; color: var(--muted);
    font-size: 13px; font-weight: 700; line-height: 1; cursor: pointer; display: inline-grid; place-items: center;
  }
  .help[aria-expanded="true"] { background: var(--primary); border-color: var(--primary); color: var(--primary-ink); }
  .bubble {
    position: relative; margin: 10px 0 12px; padding: 12px 14px; border-radius: 12px;
    background: var(--sunk); color: var(--ink); font-size: 14px; line-height: 1.5; font-weight: 400; white-space: pre-line;
  }
  .bubble::before { content: ""; position: absolute; top: -6px; left: 18px; width: 12px; height: 12px; background: var(--sunk); transform: rotate(45deg); }
  .toggle-row { display: flex; align-items: center; gap: 12px; cursor: pointer; font-size: 16px; font-weight: 550; }
  #remindChange { margin-top: 10px; }
  #remindChange[hidden], #remindToggleRow[hidden] { display: none; }
  .remind-fields { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 14px; }
  .remind-fields label { display: grid; gap: 6px; font-size: 14px; font-weight: 600; color: var(--muted); }
  .remind-fields label, .hist-filters label, .form-grid label, .med-limits label { align-content: end; }
  .ticket .extra { font-size: 15px; color: var(--muted); margin-top: -6px; }
  .ticket .extra:empty { display: none; }
  .sound-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); }
  .sound-row:last-of-type { border-bottom: 0; }
  .sound-row .lbl { font-weight: 600; }
  .sound-row .val { color: var(--muted); font-size: 14px; text-align: right; }

  .scrim { position: fixed; inset: 0; z-index: 10; background: rgba(10, 20, 18, .45); display: grid; place-items: end center; padding: 16px; }
  .scrim[hidden] { display: none; }
  @media (min-width: 600px) { .scrim { place-items: center; } }
  .dialog { width: min(440px, 100%); background: var(--surface); border-radius: var(--radius-lg); padding: 22px; box-shadow: 0 20px 50px rgba(0,0,0,.25); }
  .dialog p { margin: 0 0 20px; font-size: 16px; white-space: pre-line; }
  .dialog .buttons { display: flex; gap: 10px; justify-content: flex-end; flex-wrap: wrap; }
  .dialog .btn { min-height: 46px; font-size: 16px; }
  .toast {
    position: fixed; left: 50%; bottom: calc(24px + env(safe-area-inset-bottom)); z-index: 11;
    transform: translate(-50%, 12px); opacity: 0; pointer-events: none;
    background: var(--ink); color: var(--paper); padding: 12px 18px; border-radius: 14px;
    font-size: 15px; width: max-content; max-width: min(92vw, 520px); text-align: center; transition: opacity .2s, transform .2s;
  }
  .toast.show { opacity: 1; transform: translate(-50%, 0); }
  .toast.has-action.show { pointer-events: auto; display: flex; align-items: center; gap: 14px; text-align: left; }
  .toast-action { border: 0; background: none; color: var(--primary-soft); font-weight: 800; font-size: 15px; padding: 8px 4px; cursor: pointer; flex: none; }
  @media (max-width: 759px) { .toast { bottom: calc(150px + env(safe-area-inset-bottom)); } }
  @media (prefers-reduced-motion: reduce) { .toast, .switch span, .switch span::after { transition: none; } }
`;

const MENU_SVG = '<svg viewBox="0 0 24 24"><path d="M3 6h18v2H3V6m0 5h18v2H3v-2m0 5h18v2H3v-2z"/></svg>';
const PILL_SVG = '<svg viewBox="0 0 24 24"><g transform="rotate(-45 12 12)"><rect x="2.5" y="8" width="19" height="8" rx="4" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M6.5 8.85h5.5v6.3H6.5a3.15 3.15 0 0 1 0-6.3z" fill="currentColor"/></g></svg>';
const ICON = (d) => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const FILTER_SVG = ICON('<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>');
const DOWNLOAD_SVG = ICON('<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 20h14"/>');
const SHEET_SVG = ICON('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M8.5 12.5h7M8.5 16h7M12 11v8"/>');
const PDF_SVG = ICON('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 16.5h4"/>');
const GENERAL_SVG = ICON('<path d="M4 10a2 2 0 1 0 4 0a2 2 0 0 0-4 0M6 4v4M6 12v8M10 16a2 2 0 1 0 4 0a2 2 0 0 0-4 0M12 4v10M12 18v2M16 7a2 2 0 1 0 4 0a2 2 0 0 0-4 0M18 4v1M18 9v11"/>');
const MEDS_SVG = ICON('<path d="m4.5 12.5 8-8a4.94 4.94 0 0 1 7 7l-8 8a4.94 4.94 0 0 1-7-7M8.5 8.5l7 7"/>');
const PEOPLE_SVG = ICON('<path d="M5 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0M3 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2M16 3.13a4 4 0 0 1 0 7.75M21 21v-2a4 4 0 0 0-3-3.85"/>');
const USER_SHIELD_SVG = ICON('<path d="M6 21v-2a4 4 0 0 1 4-4h2M22 16c0 4-2.5 6-3.5 6S15 20 15 16c1 0 2.5-.5 3.5-1.5c1 1 2.5 1.5 3.5 1.5zM8 7a4 4 0 1 0 8 0a4 4 0 0 0-8 0"/>');
const CSV_SVG = ICON('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M8.5 13h7M8.5 16.5h7"/>');
const CHEVRON_SVG = ICON('<path d="m9 6 6 6-6 6"/>');
const PLUS_SVG = ICON('<path d="M12 5v14M5 12h14"/>');
const X_SVG = ICON('<path d="M18 6 6 18M6 6l12 12"/>');
const EDIT_SVG = ICON('<path d="M4 20h4L18.5 9.5a2.83 2.83 0 0 0-4-4L4 16v4M13.5 6.5l4 4"/>');
const TRASH_SVG = ICON('<path d="M4 7h16M10 11v6M14 11v6M5 7l1 12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2l1-12M9 7V4h6v3"/>');
const BELL_OFF_SVG = ICON('<path d="M9.4 5.4A6 6 0 0 1 18 11v3l1.5 3H17M14 17H4.5L6 14v-3a6 6 0 0 1 .6-2.6M10 20a2 2 0 0 0 4 0M3 3l18 18"/>');
const BELL_SVG = ICON('<path d="M6 11a6 6 0 1 1 12 0v3l1.5 3h-15L6 14zM10 20a2 2 0 0 0 4 0"/>');
const RESET_SVG = ICON('<path d="M4 4v5h5M4.6 15a8 8 0 1 0 .9-7.2L4 9"/>');
const NOTE_SVG = ICON('<path d="M5 4h11l3 3v13H5zM8.5 10h7M8.5 13.5h7M8.5 17h4"/>');
const HELVETICA = [278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584];
const HELVETICA_BOLD = [278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584];
const WIN_ANSI = { 8364: 128, 8230: 133, 8216: 145, 8217: 146, 8220: 147, 8221: 148, 8226: 149, 8211: 150, 8212: 151, 8482: 153, 338: 140, 339: 156, 352: 138, 353: 154, 381: 142, 382: 158, 376: 159 };

function pdfByte(ch) {
  const c = ch.codePointAt(0);
  if (c >= 32 && c <= 126) return c;
  if (c >= 160 && c <= 255) return c;
  return WIN_ANSI[c] || 63;
}

function pdfWidth(text, size, bold) {
  const table = bold ? HELVETICA_BOLD : HELVETICA;
  let w = 0;
  for (const ch of text) {
    const c = ch.codePointAt(0);
    const base = c >= 32 && c <= 126 ? c : (ch.normalize("NFD").codePointAt(0) || 63);
    w += base >= 32 && base <= 126 ? table[base - 32] : 556;
  }
  return (w * size) / 1000;
}

function pdfWrap(text, width, size, bold) {
  const out = [];
  for (const para of String(text).split(/\r?\n/)) {
    let line = "";
    for (const word of para.split(/\s+/).filter(Boolean)) {
      const next = line ? `${line} ${word}` : word;
      if (pdfWidth(next, size, bold) <= width) { line = next; continue; }
      if (line) out.push(line);
      line = "";
      let piece = "";
      for (const ch of word) {
        if (pdfWidth(piece + ch, size, bold) > width && piece) { out.push(piece); piece = ""; }
        piece += ch;
      }
      line = piece;
    }
    out.push(line);
  }
  return out.length ? out : [""];
}

function buildPdf({ title, subtitle, columns, rows, footer, footerLeft, logo }) {
  const W = 842, H = 595, M = 36, size = 9, lead = 12, pad = 5;
  const BRAND = "0.12 0.435 0.36", AMBER = "0.58 0.38 0", INK = "0.1 0.12 0.12", MUTED = "0.4 0.45 0.44";
  const total = columns.reduce((a, c) => a + c.w, 0);
  const cols = columns.map((c) => ({ ...c, width: ((W - 2 * M) * c.w) / total }));
  const str = (t) => `(${Array.from(String(t), (ch) => {
    const c = String.fromCharCode(pdfByte(ch));
    return c === "(" || c === ")" || c === "\\" ? `\\${c}` : c;
  }).join("")})`;
  const text = (x, y, t, sz, bold, color) => `BT /${bold ? "F2" : "F1"} ${sz} Tf ${color || INK} rg ${x.toFixed(2)} ${y.toFixed(2)} Td ${str(t)} Tj ET\n`;
  const pages = [];
  let ops = "", y = 0, zebra = false;
  const header = () => {
    let x = M;
    ops += `${BRAND} rg ${M} ${(y - lead - 2 * pad).toFixed(2)} ${W - 2 * M} ${(lead + 2 * pad).toFixed(2)} re f\n`;
    cols.forEach((c) => { ops += text(x + pad, y - lead - pad + 3, c.label, size, true, "1 1 1"); x += c.width; });
    y -= lead + 2 * pad;
    zebra = false;
  };
  const newPage = (first) => {
    if (ops) pages.push(ops);
    ops = "";
    y = H - M;
    if (first) {
      const tx = logo ? M + 46 : M;
      if (logo) ops += `q 36 0 0 36 ${M} ${(y - 36).toFixed(2)} cm /Im1 Do Q\n`;
      ops += text(tx, y - 16, title, 18, true);
      let ly = y - 30;
      for (const line of String(subtitle).split("\n")) {
        for (const part of pdfWrap(line, W - M - tx, size, false)) { ops += text(tx, ly, part, size, false, MUTED); ly -= lead; }
      }
      y = Math.min(y - 46, ly - 6);
      ops += `${BRAND} RG 1.2 w ${M} ${y.toFixed(2)} m ${W - M} ${y.toFixed(2)} l S\n`;
      y -= 12;
    }
    header();
  };
  newPage(true);
  for (const row of rows) {
    const cells = row.map((v, i) => {
      const cell = typeof v === "object" && v !== null ? v : { text: v };
      return { ...cell, lines: pdfWrap(cell.text || "", cols[i].width - 2 * pad - (cell.mark ? 10 : 0), size, false) };
    });
    const h = Math.max(...cells.map((c) => c.lines.length)) * lead + 2 * pad;
    if (y - h < M + 24) newPage(false);
    if (zebra) ops += `0.96 0.97 0.965 rg ${M} ${(y - h).toFixed(2)} ${W - 2 * M} ${h.toFixed(2)} re f\n`;
    zebra = !zebra;
    let x = M;
    cells.forEach((c, i) => {
      const shift = c.mark ? 10 : 0;
      if (c.mark) {
        const [r, g, b] = [1, 3, 5].map((k) => (parseInt(c.mark.slice(k, k + 2), 16) / 255).toFixed(3));
        ops += `${r} ${g} ${b} rg ${(x + pad).toFixed(2)} ${(y - pad - lead + 3).toFixed(2)} 7 7 re f\n`;
      }
      c.lines.forEach((line, j) => { if (line) ops += text(x + pad + shift, y - pad - (j + 1) * lead + 3, line, size, !!c.bold, c.color === "amber" ? AMBER : c.color === "muted" ? MUTED : INK); });
      x += cols[i].width;
    });
    y -= h;
    ops += `0.88 0.9 0.89 RG 0.5 w ${M} ${y.toFixed(2)} m ${W - M} ${y.toFixed(2)} l S\n`;
  }
  pages.push(ops);
  const objects = [];
  const add = (body) => { objects.push(body); return objects.length; };
  const catalog = add("");
  const pagesId = add("");
  const f1 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>");
  const f2 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>");
  let img = 0;
  if (logo) {
    let bin = "";
    for (let i = 0; i < logo.bytes.length; i++) bin += String.fromCharCode(logo.bytes[i]);
    img = add(`<< /Type /XObject /Subtype /Image /Width ${logo.width} /Height ${logo.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${bin.length} >>\nstream\n${bin}\nendstream`);
  }
  const kids = pages.map((content, i) => {
    const right = footer(i + 1, pages.length);
    let full = content + `0.88 0.9 0.89 RG 0.5 w ${M} ${M - 8} m ${W - M} ${M - 8} l S\n`;
    full += text(W - M - pdfWidth(right, 8, false), M - 20, right, 8, false, MUTED);
    if (footerLeft) full += text(M, M - 20, footerLeft, 8, false, MUTED);
    const stream = add(`<< /Length ${full.length} >>\nstream\n${full}endstream`);
    const xo = img ? ` /XObject << /Im1 ${img} 0 R >>` : "";
    return add(`<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /Font << /F1 ${f1} 0 R /F2 ${f2} 0 R >>${xo} >> /Contents ${stream} 0 R >>`);
  });
  objects[catalog - 1] = `<< /Type /Catalog /Pages ${pagesId} 0 R >>`;
  objects[pagesId - 1] = `<< /Type /Pages /Kids [${kids.map((k) => `${k} 0 R`).join(" ")}] /Count ${kids.length} >>`;
  let out = "%PDF-1.4\n%âãÏÓ\n";
  const offsets = [];
  objects.forEach((body, i) => { offsets.push(out.length); out += `${i + 1} 0 obj\n${body}\nendobj\n`; });
  const xref = out.length;
  out += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${offsets.map((o) => `${String(o).padStart(10, "0")} 00000 n \n`).join("")}`;
  out += `trailer\n<< /Size ${objects.length + 1} /Root ${catalog} 0 R /Info << /Producer (Dosary) /Title ${str(title)} >> >>\nstartxref\n${xref}\n%%EOF\n`;
  const bytes = new Uint8Array(out.length);
  for (let i = 0; i < out.length; i++) bytes[i] = out.charCodeAt(i) & 255;
  return bytes;
}

const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();

function crc32(bytes) {
  let c = 0xFFFFFFFF;
  for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 255] ^ (c >>> 8);
  return (c ^ 0xFFFFFFFF) >>> 0;
}

function buildZip(files) {
  const enc = new TextEncoder();
  const parts = [], central = [];
  let offset = 0;
  const u16 = (v) => [v & 255, (v >>> 8) & 255];
  const u32 = (v) => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255];
  for (const [name, content] of files) {
    const data = typeof content === "string" ? enc.encode(content) : content;
    const nameBytes = enc.encode(name);
    const crc = crc32(data);
    const head = [...u32(0x04034b50), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nameBytes.length), ...u16(0)];
    parts.push(new Uint8Array(head), nameBytes, data);
    central.push(new Uint8Array([...u32(0x02014b50), ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nameBytes.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(offset)]), nameBytes);
    offset += head.length + nameBytes.length + data.length;
  }
  const size = central.reduce((a, b) => a + b.length, 0);
  const end = new Uint8Array([...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(size), ...u32(offset), ...u16(0)]);
  return new Blob([...parts, ...central, end], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
}

const xmlEsc = (v) => String(v).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "");

function tint(hex, amount = 0.78) {
  return [1, 3, 5].map((k) => Math.round(parseInt(hex.slice(k, k + 2), 16) + (255 - parseInt(hex.slice(k, k + 2), 16)) * amount).toString(16).padStart(2, "0")).join("").toUpperCase();
}

function buildXlsx({ sheet, title, lines, columns, rows, footer, logo, tints = [] }) {
  const col = (i) => { let s = ""; i += 1; while (i) { const m = (i - 1) % 26; s = String.fromCharCode(65 + m) + s; i = Math.floor((i - 1) / 26); } return s; };
  const HEAD = 3 + lines.length;
  const cell = (ref, v, style) => {
    if (v === null || v === undefined || v === "") return style ? `<c r="${ref}" s="${style}"/>` : "";
    if (typeof v === "object") {
      if (typeof v.n === "number") return `<c r="${ref}" s="${v.s || style || 0}"><v>${v.n}</v></c>`;
      return `<c r="${ref}" s="${v.s || style || 0}" t="inlineStr"><is><t xml:space="preserve">${xmlEsc(v.text)}</t></is></c>`;
    }
    return `<c r="${ref}" s="${style || 0}" t="inlineStr"><is><t xml:space="preserve">${xmlEsc(v)}</t></is></c>`;
  };
  const last = col(columns.length - 1);
  let data = `<row r="1" ht="26" customHeight="1">${cell("B1", title, 1)}</row>`;
  lines.forEach((line, i) => { data += `<row r="${i + 2}">${cell(`B${i + 2}`, line, 2)}</row>`; });
  data += `<row r="${HEAD}" ht="22" customHeight="1">${columns.map((c, i) => cell(`${col(i)}${HEAD}`, c.label, 3)).join("")}</row>`;
  rows.forEach((r, ri) => {
    const n = HEAD + 1 + ri;
    data += `<row r="${n}">${r.map((v, i) => cell(`${col(i)}${n}`, v, 4)).join("")}</row>`;
  });
  const end = HEAD + Math.max(rows.length, 1);
  const sheetXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>
<dimension ref="A1:${last}${end}"/>
<sheetViews><sheetView workbookViewId="0" showGridLines="0"><pane ySplit="${HEAD}" topLeftCell="A${HEAD + 1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>
<sheetFormatPr defaultRowHeight="18"/>
<cols>${columns.map((c, i) => `<col min="${i + 1}" max="${i + 1}" width="${c.width}" customWidth="1"/>`).join("")}</cols>
<sheetData>${data}</sheetData>
<autoFilter ref="A${HEAD}:${last}${end}"/>
<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>
<pageSetup orientation="landscape" paperSize="9" fitToWidth="1" fitToHeight="0"/>
<headerFooter><oddFooter>&amp;L${xmlEsc(footer)}&amp;R&amp;P / &amp;N</oddFooter></headerFooter>
${logo ? '<drawing r:id="rId1"/>' : ""}
</worksheet>`;
  const styles = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="2"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/><numFmt numFmtId="165" formatCode="hh:mm"/></numFmts>
<fonts count="5"><font><sz val="11"/><color rgb="FF1A1F1E"/><name val="Calibri"/></font><font><b/><sz val="18"/><color rgb="FF1F6F5C"/><name val="Calibri"/></font><font><sz val="10"/><color rgb="FF667370"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font><font><sz val="11"/><color rgb="FF946200"/><name val="Calibri"/></font></fonts>
<fills count="${4 + tints.length}"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1F6F5C"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFF4F6F5"/></patternFill></fill>${tints.map((c) => `<fill><patternFill patternType="solid"><fgColor rgb="FF${tint(c)}"/></patternFill></fill>`).join("")}</fills>
<borders count="2"><border/><border><bottom style="thin"><color rgb="FFDCE2E0"/></bottom></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="${8 + tints.length}">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"><alignment vertical="center"/></xf>
<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="3" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"><alignment vertical="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="top"/></xf>
<xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="top"/></xf>
<xf numFmtId="0" fontId="4" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
${tints.map((_, i) => `<xf numFmtId="0" fontId="0" fillId="${4 + i}" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>`).join("\n")}
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>`;
  const files = [
    ["[Content_Types].xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${logo ? '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>' : ""}<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>`],
    ["_rels/.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>`],
    ["docProps/core.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>${xmlEsc(title)}</dc:title><dc:creator>Dosary</dc:creator></cp:coreProperties>`],
    ["xl/workbook.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="${xmlEsc(sheet.slice(0, 31))}" sheetId="1" r:id="rId1"/></sheets><definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">'${xmlEsc(sheet.slice(0, 31))}'!$A$${HEAD}:$${last}$${end}</definedName><definedName name="_xlnm.Print_Titles" localSheetId="0">'${xmlEsc(sheet.slice(0, 31))}'!$${HEAD}:$${HEAD}</definedName></definedNames></workbook>`],
    ["xl/_rels/workbook.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`],
    ["xl/styles.xml", styles],
    ["xl/worksheets/sheet1.xml", sheetXml],
  ];
  if (logo) {
    const px = 9525;
    files.push(
      ["xl/worksheets/_rels/sheet1.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>`],
      ["xl/drawings/_rels/drawing1.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/logo.png"/></Relationships>`],
      ["xl/drawings/drawing1.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><xdr:oneCellAnchor><xdr:from><xdr:col>0</xdr:col><xdr:colOff>${8 * px}</xdr:colOff><xdr:row>0</xdr:row><xdr:rowOff>${4 * px}</xdr:rowOff></xdr:from><xdr:ext cx="${48 * px}" cy="${48 * px}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Dosary"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr><xdr:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill><xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${48 * px}" cy="${48 * px}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>`],
      ["xl/media/logo.png", logo],
    );
  }
  return buildZip(files);
}

const REFRESH_SVG = '<svg viewBox="0 0 24 24"><path d="M17.65 6.35A7.96 7.96 0 0 0 12 4a8 8 0 1 0 7.73 10h-2.08A6 6 0 1 1 12 6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/></svg>';

const pad = (n) => String(n).padStart(2, "0");
const toDateStr = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const toTimeStr = (d) => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
const parseTakenAt = (s) => new Date(s.replace(" ", "T"));
const toTakenAt = (d) => `${toDateStr(d)} ${toTimeStr(d)}`;
const same = (a, b) => String(a).toLocaleLowerCase() === String(b).toLocaleLowerCase();
const byName = (a, b) => a.localeCompare(b, undefined, { sensitivity: "base" });
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const initials = (name) => name.trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
function colorFor(name) {
  let h = 0;
  for (const ch of name.toLocaleLowerCase()) h = (h * 31 + ch.codePointAt(0)) >>> 0;
  return PERSON_COLORS[h % PERSON_COLORS.length];
}

async function loadLanguages() {
  const out = {};
  await Promise.all(LANGUAGES.map(async (lang) => {
    try {
      const url = new URL(`${lang}.json`, I18N_BASE);
      url.search = new URL(import.meta.url).search;
      const res = await fetch(url, { cache: "no-cache" });
      out[lang] = res.ok ? await res.json() : {};
    } catch (e) {
      out[lang] = {};
    }
  }));
  return out;
}

function lookup(dict, key) {
  let node = dict;
  for (const part of key.split(".")) {
    if (!node || typeof node !== "object") return undefined;
    node = node[part];
  }
  return typeof node === "string" ? node : undefined;
}

class DosaryPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = { entries: [], settings: { ios_sound: "", notify: [], people: [], medications: [], reminders: [] } };
    this._i18n = {};
    this._lang = DEFAULT_LANGUAGE;
    this._tabName = "log";
    this._shown = PAGE;
    this._filter = "";
    this._hf = { med: "", status: "", period: "", day: "", notes: "" };
    this._built = false;
    this._busy = false;
    this._resetForm();
  }

  _resetForm() {
    this._form = {
      person: "",
      newPerson: false,
      medication: "",
      newMedication: false,
      amount: "",
      unit: "mg",
      suggested: false,
      doseTouched: false,
      date: "",
      time: "",
      whenTouched: false,
      whenOpen: false,
      editing: null,
      remindOn: false,
      remindEvery: "",
      remindDays: "",
      remindChange: "",
      notes: "",
      status: "taken",
    };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    this.classList.toggle("dark", !!(hass.themes && hass.themes.darkMode));
    if (first) this._init();
  }

  set narrow(v) {
    this._narrow = v;
    const b = this._built && this.$("menu");
    if (b) b.hidden = !v;
  }

  set panel(_p) {}

  async _init() {
    this._i18n = await loadLanguages();
    let error = null;
    try {
      this._data = await this._api("GET", "data");
      this._targets = this._data.targets || {};
      this._profiles = this._data.profiles || [];
      this._serverVersion = this._data.version || "";
      this._filesVersion = this._data.files_version || "";
      this._me = this._data.me || null;
      this._users = this._data.users || [];
    } catch (err) {
      error = err;
    }
    this._lang = this._resolveLanguage();
    this._build();
    if (error) this._toast(this.t("toast.load_failed", { error: this._errMsg(error) }));
    else this._reportDetectedLanguage();
  }

  connectedCallback() {
    this._timer = setInterval(() => {
      if (document.visibilityState === "visible" && this._built) this._load(true);
    }, 30000);
    this._clock = setInterval(() => {
      if (this._built && !this._form.whenTouched) this._renderWhen();
    }, 20000);
    this._onVis = () => {
      if (document.visibilityState !== "visible" || !this._built) return;
      this._load(true);
    };
    document.addEventListener("visibilitychange", this._onVis);
    this._onResizeBound = () => this._onResize();
    window.addEventListener("resize", this._onResizeBound);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    clearInterval(this._clock);
    document.removeEventListener("visibilitychange", this._onVis);
    window.removeEventListener("resize", this._onResizeBound);
  }

  _haLanguage() {
    const ha = String((this._hass && (this._hass.language || (this._hass.locale && this._hass.locale.language))) || "").split("-")[0].toLowerCase();
    return LANGUAGES.includes(ha) ? ha : "";
  }

  _resolveLanguage() {
    const chosen = this._me && this._me.language;
    if (LANGUAGES.includes(chosen)) return chosen;
    return this._haLanguage() || DEFAULT_LANGUAGE;
  }

  async _reportDetectedLanguage() {
    const me = this._me;
    const detected = this._haLanguage();
    if (!me || !me.id || this._reportedLanguage || (me.language && me.language !== "auto") || !detected || me.detected === detected) return;
    this._reportedLanguage = true;
    try { await this._api("PUT", "language", { language: "auto", detected }); } catch (err) { }
  }

  t(key, values) {
    let text = lookup(this._i18n[this._lang], key) ?? lookup(this._i18n[DEFAULT_LANGUAGE], key) ?? key;
    if (values) for (const [k, v] of Object.entries(values)) text = text.split(`{${k}}`).join(String(v));
    return text;
  }

  get _locale() { return lookup(this._i18n[this._lang], "meta.locale") || "en-GB"; }

  _syncUnitLabels() {
    const select = this.$("unit");
    if (!select) return;
    const amount = this.$("amount")?.value.trim();
    const label = (n) => { for (const o of select.options) o.textContent = this._unit(o.value, n); };
    if (select.dataset.fixedFor !== this._lang && select.offsetWidth) {
      select.style.width = "";
      label(undefined);
      let width = select.getBoundingClientRect().width;
      label("1");
      width = Math.max(width, select.getBoundingClientRect().width);
      select.style.width = `${Math.ceil(width)}px`;
      select.dataset.fixedFor = this._lang;
    }
    label(amount || undefined);
  }

  _unit(code, amount) {
    const n = Number(String(amount ?? "").replace(",", "."));
    if (amount !== undefined && Number.isFinite(n) && new Intl.PluralRules(this._locale).select(n) === "one") {
      const one = this.t(`units_one.${code}`);
      if (one !== `units_one.${code}`) return one;
    }
    return this.t(`units.${code}`);
  }

  _doseText(amount, unit) {
    if (!amount) return "";
    const n = Number(amount);
    const num = Number.isFinite(n) ? n.toLocaleString(this._locale, { maximumFractionDigits: 3 }) : amount;
    return `${num} ${this._unit(unit, amount)}`;
  }

  _fmtDuration(hours) {
    const total = Math.round(hours * 60);
    const h = Math.floor(total / 60), m = total % 60;
    if (!h) return this.t("time.minutes_short", { m });
    return m ? this.t("time.hours_minutes_short", { h, m: pad(m) }) : this.t("time.hours_short", { h });
  }

  _fmtGap(hours) {
    if (hours < 24) return this._fmtDuration(hours);
    const days = Math.floor(hours / 24 + 1e-9);
    const units = [[365, "time.year_one", "time.year_many"], [30, "time.month_one", "time.month_many"], [7, "time.week_one", "time.week_many"], [1, "time.day_one", "time.day_many"]];
    const [size, one, many] = units.find(([d]) => days >= d);
    const n = Math.floor(days / size);
    return this.t(n === 1 ? one : many, { n });
  }

  _fmtGapExact(hours) {
    if (hours < 24) return this._fmtDuration(hours);
    let mins = Math.round(hours * 60);
    const parts = [];
    for (const [size, one, many] of [[525600, "time.year_one", "time.year_many"], [10080, "time.week_one", "time.week_many"], [1440, "time.day_one", "time.day_many"]]) {
      const n = Math.floor(mins / size);
      if (n) parts.push(this.t(n === 1 ? one : many, { n }));
      mins -= n * size;
    }
    if (mins) parts.push(this._fmtDuration(mins / 60));
    return parts.join(" ");
  }

  _fmtShortDate(d) { return d.toLocaleDateString(this._locale, { day: "numeric", month: "short" }); }

  _fmtWhen(d) {
    const days = this._daysAgo(d);
    if (days === 0) return this.t("time.today_at", { time: toTimeStr(d) });
    if (days === 1) return this.t("time.yesterday_at", { time: toTimeStr(d) });
    if (days === -1) return this.t("time.tomorrow_at", { time: toTimeStr(d) });
    return this.t("time.date_at", { date: this._fmtShortDate(d), time: toTimeStr(d) });
  }

  _daysAgo(d) {
    const a = new Date(); a.setHours(0, 0, 0, 0);
    const b = new Date(d); b.setHours(0, 0, 0, 0);
    return Math.round((a - b) / 86400000);
  }

  _ago(d) {
    const diff = Date.now() - d.getTime();
    if (diff < 0) return this.t("time.in", { duration: this._fmtDuration(-diff / 3600000) });
    const min = Math.floor(diff / 60000);
    if (min < 1) return this.t("time.just_now");
    if (min < 60) return this.t("time.minutes_ago", { n: min });
    if (min < 1440) return this.t("time.ago", { duration: this._fmtDuration(diff / 3600000) });
    const days = Math.floor(min / 1440);
    return days === 1 ? this.t("time.day_ago") : this.t("time.days_ago", { n: days });
  }

  _dayLabel(d) {
    const days = this._daysAgo(d);
    if (days === 0) return this.t("time.today");
    if (days === 1) return this.t("time.yesterday");
    const s = d.toLocaleDateString(this._locale, { weekday: "long", day: "numeric", month: "long" });
    return s.charAt(0).toUpperCase() + s.slice(1);
  }

  $(id) { return this.shadowRoot.getElementById(id); }

  _api(method, path, body) { return this._hass.callApi(method, `dosary/${path}`, body); }

  _errMsg(err) {
    if (!err) return this.t("toast.unknown_error");
    if (err.body && err.body.message) return err.body.message;
    if (err.message) return err.message;
    if (typeof err.error === "string") return err.error;
    return this.t("toast.no_connection");
  }

  _toast(msg, action) {
    const el = this.$("toast");
    if (!el) return;
    el.textContent = msg;
    if (action) {
      const b = document.createElement("button");
      b.className = "toast-action";
      b.textContent = action.label;
      b.addEventListener("click", () => { el.classList.remove("show"); action.run(); });
      el.appendChild(b);
    }
    el.classList.toggle("has-action", !!action);
    el.classList.add("show");
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => el.classList.remove("show"), action ? 6000 : 2800);
  }

  _confirm(message, confirmLabel, danger) {
    return new Promise((resolve) => {
      const scrim = this.$("dialog");
      this.$("dialogText").textContent = message;
      const ok = this.$("dialogOk");
      ok.textContent = confirmLabel;
      ok.classList.toggle("danger", !!danger);
      scrim.hidden = false;
      const prev = this.shadowRoot.activeElement;
      ok.focus();
      const done = (value) => {
        scrim.hidden = true;
        ok.onclick = null; this.$("dialogCancel").onclick = null; scrim.onkeydown = null; scrim.onclick = null;
        if (prev && prev.focus) prev.focus();
        resolve(value);
      };
      ok.onclick = () => done(true);
      this.$("dialogCancel").onclick = () => done(false);
      scrim.onclick = (e) => { if (e.target === scrim) done(false); };
      scrim.onkeydown = (e) => { if (e.key === "Escape") done(false); };
    });
  }

  async _load(quiet) {
    try {
      this._apply(await this._api("GET", "data"));
    } catch (err) {
      if (!quiet) this._toast(this.t("toast.load_failed", { error: this._errMsg(err) }));
    }
  }

  _apply(data) {
    if (!data || !Array.isArray(data.entries)) return;
    if (data.targets) this._targets = data.targets;
    if (data.profiles) this._profiles = data.profiles;
    if ("me" in data) this._checkVersion(data.version, data.files_version);
    if ("me" in data) this._checkStorage(data.problems);
    if (data.me && Array.isArray(data.me.perms) && !data.me.perms.length) {
      this._me = data.me;
      this._data = data;
      this._lang = this._resolveLanguage();
      this._buildNoAccess();
      return;
    }
    if (this._noAccess) { this._noAccess = false; this._built = false; this._lang = ""; }
    if (data.me) {
      const before = JSON.stringify(this._me && this._me.perms);
      this._me = data.me;
      this._users = data.users || [];
      if (this._built && before !== JSON.stringify(data.me.perms)) { this._applyPerms(); this._renderSettings(); this._showSub(); }
      else if (this._built) this._renderUsers();
    }
    this._data = data;
    this._reportDetectedLanguage();
    const lang = this._resolveLanguage();
    if (lang !== this._lang) {
      this._lang = lang;
      this._build();
    } else {
      this._render();
    }
  }

  get _settings() { return this._data.settings; }
  _lsGet(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }
  _lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  _people() { return [...this._settings.people].sort(byName); }
  _medNames() { return this._settings.medications.map((m) => m.name).sort(byName); }
  _medCfg(name) { return this._settings.medications.find((m) => same(m.name, name)); }
  _sorted() { return [...this._data.entries].sort((a, b) => b.taken_at.localeCompare(a.taken_at)); }
  _taken() { return this._sorted().filter((e) => (e.status || "taken") !== "skipped"); }
  _timing() { return { fixed_window_h: 2, interval_window_h: 1, interval_tolerance_min: 0, day_tolerance_d: 1, ...(this._settings.timing || {}) }; }

  _nextAfterDose(r, at) {
    const step = r.interval_h * 3600000;
    const times = this._data.entries
      .filter((e) => same(e.person, r.person) && same(e.medication, r.medication))
      .map((e) => parseTakenAt(e.taken_at).getTime())
      .filter((t) => at === undefined || t < at.getTime());
    if (at !== undefined) times.push(at.getTime());
    times.sort((a, b) => a - b);
    if (!times.length) return null;
    const tolerance = this._timing().interval_tolerance_min * 60000;
    let anchor = null;
    for (const t of times) anchor = anchor !== null && Math.abs(t - (anchor + step)) <= tolerance ? anchor + step : t;
    return new Date(anchor + step);
  }

  _showTip(el) {
    const tip = this.$("tip");
    if (!tip) return;
    if (!el || !el.dataset.tip) { tip.hidden = true; return; }
    tip.textContent = el.dataset.tip;
    tip.hidden = false;
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    const left = Math.max(6, Math.min(window.innerWidth - w - 6, r.left + r.width / 2 - w / 2));
    const top = r.top - h - 6 >= 6 ? r.top - h - 6 : r.bottom + 6;
    tip.style.left = `${left}px`;
    tip.style.top = `${top}px`;
  }

  _html() {
    const t = (k, v) => esc(this.t(k, v));
    const tab = (id, key) => `<button role="tab" data-tab="${id}" aria-selected="false">${t(key)}</button>`;
    return `
      <div class="tip" id="tip" role="tooltip" hidden></div>
      <div class="bar">
        <div class="bar-inner">
          <button class="icon-btn" id="menu" title="${t("app.menu")}" aria-label="${t("app.menu")}" hidden>${MENU_SVG}</button>
          <div class="brand">${PILL_SVG}<span>Dosary</span></div>
          <button class="icon-btn" id="refresh" title="${t("app.refresh")}" aria-label="${t("app.refresh")}">${REFRESH_SVG}</button>
        </div>
        <nav role="tablist">
          ${tab("home", "nav.log")}${tab("log", "nav.log")}${tab("history", "nav.history")}${tab("reminders", "nav.reminders")}${tab("settings", "nav.settings")}
        </nav>
      </div>
      <main>
        <div class="update-banner" id="updateBanner" hidden></div>
        <div class="update-banner storage-banner" id="storageBanner" role="alert" hidden></div>
        <section id="tab-home" hidden><div id="home"></div></section>
        <section id="tab-log">
          <div class="split">
            <div class="panel" id="formPanel">
              <div class="editing-bar"><span id="editingText">${t("form.editing")}</span></div>
              <div class="step">
                <span class="step-label" id="lblWho">${t("form.who")}</span>
                <div class="chips" id="personChips" role="group" aria-labelledby="lblWho"></div>
                <input class="field new-name" id="newPerson" placeholder="${t("form.type_name")}" autocomplete="off" hidden>
              </div>
              <div class="step">
                <span class="step-label" id="lblMed">${t("form.medication")}</span>
                <div class="chips" id="medChips" role="group" aria-labelledby="lblMed"></div>
                <input class="field new-name" id="newMed" placeholder="${t("form.medication_name")}" autocomplete="off" hidden>
                <div class="med-note" id="medNote" hidden></div>
                <div class="hint" id="lastDose"></div>
              </div>
              <div class="step">
                <span class="step-label">${t("form.dose")}</span>
                <div class="dose-row">
                  <input class="field amount" id="amount" type="text" inputmode="decimal" placeholder="—" aria-label="${t("form.dose_amount")}" autocomplete="off">
                  <select class="field" id="unit" aria-label="${t("form.dose_unit")}"></select>
                </div>
                <div class="recent" id="recent"></div>
              </div>
              <div class="step">
                <span class="step-label">${t("form.when")}</span>
                <button class="when-btn" id="whenBtn" aria-expanded="false"><span id="whenText"></span><small>${t("form.change")}</small></button>
                <div class="when-edit" id="whenEdit" hidden>
                  <input class="field" type="date" id="date" aria-label="${t("form.date")}">
                  <input class="field" type="time" id="time" aria-label="${t("form.time")}">
                  <button class="link" id="setNow">${t("form.now")}</button>
                </div>
              </div>
              <div class="step">
                <label class="step-label" for="notes">${t("form.notes")}</label>
                <input class="field" id="notes" maxlength="200" placeholder="${t("form.notes_placeholder")}" autocomplete="off">
              </div>
              <div class="step need-reminders" id="remindStep">
                <div class="with-help" id="remindToggleRow">
                  <label class="toggle-row"><span class="switch"><input type="checkbox" id="remindOn"><span></span></span>${t("remind.toggle")}</label>
                  ${this._helpButton("remind")}
                </div>
                ${this._helpBubble("remind")}
                <div class="remind-fields" id="remindFields" hidden>
                  <label>${t("remind.every")}<input class="field" type="number" id="remindEvery" min="0.25" max="168" step="0.5" inputmode="decimal" placeholder="${t("form.example", { value: "8" })}"></label>
                  <label>${t("remind.days")}<input class="field" type="number" id="remindDays" min="1" max="365" step="1" inputmode="numeric" placeholder="${t("form.example", { value: "3" })}"></label>
                </div>
                <div class="hint" id="remindHint"></div>
                <button type="button" class="pill-btn" id="remindChange" hidden></button>
              </div>
              <div class="ticket-dock">
                <div class="ticket">
                  <div class="sentence" id="sentence"></div>
                  <div class="extra" id="ticketExtra"></div>
                  <div class="notice" id="notice"></div>
                  <div class="save-row">
                    <button class="btn" id="save">${t("form.save")}</button>
                    <button class="btn quiet" id="cancelEdit">${t("form.cancel")}</button>
                  </div>
                </div>
              </div>
            </div>
            <div class="sticky">
              <div class="panel">
                <h2>${t("today.title")}</h2>
                <div id="todayList" class="compact"></div>
              </div>
              <div class="panel">
                <h2>${t("today.upcoming")}</h2>
                <div id="upcomingList"></div>
              </div>
            </div>
          </div>
        </section>

        <section id="tab-history" hidden>
          <div class="hist-layout">
            <aside class="panel hist-pane hist-side" id="histSide" role="dialog" aria-labelledby="histSideTitle">
              <div class="pane-head"><h2 id="histSideTitle">${t("history.filters")}</h2><button class="round-btn pane-close" data-close-pane aria-label="${t("layout.close")}">×</button></div>
              <div class="side-people">
                <span class="side-label">${t("csv.person")}</span>
                <div class="filters stacked" id="filtersSide"></div>
              </div>
              <div class="hist-filters" id="histFilters">
                <label>${t("history.f_medication")}<select class="field" id="fMed"></select></label>
                <label>${t("history.f_status")}<select class="field" id="fStatus">
                  <option value="">${t("history.f_all")}</option>
                  <option value="taken">${t("history.f_taken")}</option>
                  <option value="skipped">${t("history.f_skipped")}</option>
                </select></label>
                <label class="period" id="fPeriodField">${t("history.f_period")}<select class="field" id="fPeriod">
                  <option value="">${t("history.f_any_day")}</option>
                  <option value="today">${t("history.f_today")}</option>
                  <option value="yesterday">${t("history.f_yesterday")}</option>
                  <option value="7">${t("history.f_7")}</option>
                  <option value="30">${t("history.f_30")}</option>
                  <option value="day">${t("history.f_day")}</option>
                </select></label>
                <label id="fDayField" hidden>${t("history.f_date")}<input class="field" type="date" id="fDay"></label>
                <label class="wide">${t("history.f_notes")}<input class="field" type="search" id="fNotes" placeholder="${t("form.example", { value: "38" })}" autocomplete="off"></label>
              </div>
              <div class="pane-foot">
                <button class="btn quiet" id="fClearSide">${t("history.f_clear")}</button>
                <button class="btn pane-only" id="fDone" data-close-pane></button>
              </div>
            </aside>
            <div class="panel hist-main">
              <div class="panel-head hist-head"><h2>${t("history.title")}</h2>
                <div class="hist-tools">
                  <button class="tool-btn" id="openFilters" aria-haspopup="dialog">${FILTER_SVG}<span>${t("history.filters")}</span><span class="badge" id="filterBadge" hidden></span></button>
                  <div class="menu-wrap">
                    <button class="tool-btn" id="exportBtn" aria-haspopup="menu" aria-expanded="false">${DOWNLOAD_SVG}<span>${t("history.export")}</span></button>
                    <div class="pop-menu" id="exportMenu" role="menu" hidden>
                      <button role="menuitem" data-export="xlsx">${SHEET_SVG}<span>${t("history.export_xlsx")}</span></button>
                      <button role="menuitem" data-export="csv">${CSV_SVG}<span>${t("history.export_csv")}</span></button>
                      <button role="menuitem" data-export="pdf">${PDF_SVG}<span>${t("history.export_pdf")}</span></button>
                    </div>
                  </div>
                </div>
              </div>
              <div class="filters quick" id="filters"></div>
              <div class="hist-count"><span id="histCount"></span><button class="link" id="fClear" hidden>${t("history.f_clear")}</button></div>
              <div class="h-headrow" aria-hidden="true"><span>${t("csv.time")}</span><span>${t("csv.medication")}</span><span>${t("csv.person")}</span><span>${t("csv.interval")}</span><span>${t("csv.notes")}</span><span></span></div>
              <div id="history"></div>
              <button class="btn quiet more" id="showMore" hidden>${t("history.more")}</button>
            </div>
            <aside class="panel hist-pane hist-detail" id="histDetail" role="dialog" aria-labelledby="histDetailTitle">
              <div class="pane-head"><h2 id="histDetailTitle"></h2><button class="round-btn pane-close" data-close-pane aria-label="${t("layout.close")}">×</button></div>
              <div id="histDetailBody"></div>
            </aside>
          </div>
          <div class="hist-scrim" id="histScrim" hidden></div>
        </section>

        <section id="tab-reminders" hidden>
          <div class="split even">
            <div class="panel need-reminders" id="remPanel">
              <h2 id="remTitle">${t("reminders.new")}</h2>
              <div class="form-grid">
                <div class="two">
                  <label>${t("reminders.person")}<select class="field" id="rPerson"></select></label>
                  <label>${t("reminders.medication")}<select class="field" id="rMed"></select></label>
                </div>
                <div class="rem-field">
                  <span class="rem-label" id="rModeLabel">${t("reminders.when")}</span>
                  <div class="rchips" id="rModeChips" role="group" aria-labelledby="rModeLabel">
                    <button type="button" data-mode="times" aria-pressed="true">${t("reminders.mode_times")}</button>
                    <button type="button" data-mode="interval" aria-pressed="false">${t("reminders.mode_interval")}</button>
                  </div>
                  <input type="hidden" id="rMode" value="times">
                </div>
                <div id="rTimesField" class="field-help">
                  <div class="with-help"><label for="rTimes">${t("reminders.times_label")}</label>${this._helpButton("times")}</div>
                  ${this._helpBubble("times")}
                  <input class="field" type="text" id="rTimes" placeholder="${t("reminders.times_placeholder")}" inputmode="decimal" autocomplete="off">
                </div>
                <div class="rem-field" id="rRepeatField">
                  <span class="rem-label" id="rRepeatLabel">${t("reminders.repeat")}</span>
                  <div class="rchips" id="rRepeatChips" role="group" aria-labelledby="rRepeatLabel">
                    <button type="button" data-repeat="daily" aria-pressed="true">${t("reminders.repeat_daily")}</button>
                    <button type="button" data-repeat="days" aria-pressed="false">${t("reminders.repeat_days")}</button>
                    <button type="button" data-repeat="weekdays" aria-pressed="false">${t("reminders.repeat_weekdays")}</button>
                    <button type="button" data-repeat="monthly" aria-pressed="false">${t("reminders.repeat_monthly")}</button>
                  </div>
                  <input type="hidden" id="rRepeat" value="daily">
                  <div class="rep-box" id="rDaysBox" hidden>
                    <label class="inline">${t("reminders.every_before_day")}<input class="field num" type="number" id="rEveryDays" min="2" max="365" step="1" inputmode="numeric"><span data-unit="day"></span></label>
                  </div>
                  <div class="rep-box" id="rWeekBox" hidden>
                    <span class="rem-label">${t("reminders.days")}</span>
                    <div class="weekdays" id="rWeekdays" role="group" aria-label="${t("reminders.days")}">${[0, 1, 2, 3, 4, 5, 6].map((i) => `<button type="button" data-wd="${i}" aria-pressed="false" aria-label="${esc(this._weekdayName(i))}">${esc(this._weekdayName(i, "chip"))}</button>`).join("")}</div>
                    <label class="inline">${t("reminders.every_before_week")}<input class="field num" type="number" id="rEveryWeeks" min="1" max="52" step="1" inputmode="numeric"><span data-unit="week"></span></label>
                  </div>
                  <div class="rep-box" id="rMonthBox" hidden>
                    <label class="inline radio"><input type="radio" name="rMonthMode" value="day" checked>${t("reminders.on_day")}<input class="field num" type="number" id="rMonthDay" min="1" max="31" step="1" inputmode="numeric"></label>
                    <label class="inline radio"><input type="radio" name="rMonthMode" value="nth"><span id="rNthPrefix"></span><select class="field" id="rNth" aria-label="${t("reminders.which")}"></select><select class="field" id="rNthWd" aria-label="${t("reminders.weekday")}">${[0, 1, 2, 3, 4, 5, 6].map((i) => `<option value="${i}">${esc(this._weekdayName(i))}</option>`).join("")}</select></label>
                    <p class="hint">${t("reminders.month_hint")}</p>
                    <label class="inline">${t("reminders.every_before_month")}<input class="field num" type="number" id="rEveryMonths" min="1" max="24" step="1" inputmode="numeric"><span data-unit="month"></span></label>
                  </div>
                  <label id="rStartField" hidden>${t("reminders.starts_on")}<input class="field" type="date" id="rStart"></label>
                </div>
                <label id="rIntervalField" hidden>${t("reminders.interval_label")}
                  <input class="field" type="number" id="rInterval" min="0.25" max="168" step="0.25" inputmode="decimal" placeholder="${t("form.example", { value: "8" })}">
                </label>
                <div class="rem-end">
                  <label>${t("reminders.until")}<input class="field" type="date" id="rUntil"></label>
                  <label>${t("reminders.until_time")}<input class="field" type="time" id="rUntilTime"></label>
                  <p class="hint">${t("reminders.until_hint")}</p>
                </div>
                <p class="hint rem-preview" id="rPreview" hidden></p>
                <label id="rNextField" hidden>${t("reminders.next_label")}<input class="field" type="datetime-local" id="rNext" step="60"></label>
                <div class="rem-buttons">
                  <button class="btn quiet" id="cancelRem" hidden>${t("form.cancel")}</button>
                  <button class="btn" id="addReminder">${t("reminders.add")}</button>
                </div>
              </div>
            </div>
            <div class="panel">
              <h2>${t("reminders.list")}</h2>
              <div id="reminders"></div>
            </div>
            <div class="new-rem need-reminders"><button class="cta" id="newRem" type="button">${t("reminders.create")}</button></div>
          </div>
        </section>

        <section id="tab-settings" hidden>
          <div class="set-menu" id="setMenu">
            <button data-sub="general"><span class="menu-ico">${GENERAL_SVG}</span><span class="grow"><span class="med-name">${t("settings.general")}</span><span class="sub">${t("settings.sub_general")}</span></span>${CHEVRON_SVG}</button>
            <button data-sub="meds"><span class="menu-ico">${MEDS_SVG}</span><span class="grow"><span class="med-name">${t("settings.medications_title")}</span><span class="sub" id="subMeds"></span></span>${CHEVRON_SVG}</button>
            <button data-sub="people"><span class="menu-ico">${PEOPLE_SVG}</span><span class="grow"><span class="med-name">${t("settings.people_title")}</span><span class="sub" id="subPeople"></span></span>${CHEVRON_SVG}</button>
            <button data-sub="users" class="need-admin"><span class="menu-ico">${USER_SHIELD_SVG}</span><span class="grow"><span class="med-name">${t("settings.users_title")}</span><span class="sub">${t("settings.sub_users")}</span></span>${CHEVRON_SVG}</button>
          </div>
          <div class="set-back" id="setBack">
            <button class="link back-btn" id="setBackBtn">${CHEVRON_SVG}<span>${t("nav.settings")}</span></button>
            <h2 id="setTitle"></h2>
          </div>
          <div class="seg sub-seg" id="setSeg" role="tablist">
            <button role="tab" data-sub="general">${t("settings.general")}</button><button role="tab" data-sub="meds">${t("settings.medications_title")}</button><button role="tab" data-sub="people">${t("settings.people_title")}</button><button role="tab" data-sub="users" class="need-admin">${t("settings.users_title")}</button>
          </div>
          <div class="settings-grid" id="sub-general">
            <div>
              <div class="panel">
                <h2>${t("layout.title")}</h2>
                <div class="seg" id="layoutSeg" role="group"></div>
                <h3 class="sub-title">${t("layout.color_title")}</h3>
                <div class="seg" id="accentSeg" role="group"></div>
                <p class="prose" style="margin:12px 0 0">${t("layout.hint")}</p>
              </div>
              <div class="panel">
                <h2>${t("settings.language_title")}</h2>
                <div class="seg" id="languageSeg" role="group"></div>
                <p class="prose" style="margin:12px 0 0">${t("settings.language_hint")}</p>
              </div>
            </div>
            <div>
              <div class="panel need-notify">
                <h2>${t("settings.notify_title")}</h2>
                <div id="notifyList"></div>
                <p class="prose" id="notifyHint" style="margin-top:10px"></p>
                <button class="btn quiet need-alerts" id="testNotify">${t("settings.test")}</button>
              </div>
              <div class="panel need-admin">
                <h2 class="with-help"><span>${t("settings.timing_title")}</span>${this._helpButton("timing")}</h2>
                ${this._helpBubble("timing")}
                <div class="med-limits timing" id="timingSettings">
                  <label>${t("settings.fixed_window")}
                    <input class="field" type="number" data-timing="fixed_window_h" min="0.5" max="6" step="0.5" inputmode="decimal"></label>
                  <label>${t("settings.interval_window")}
                    <input class="field" type="number" data-timing="interval_window_h" min="0.5" max="6" step="0.5" inputmode="decimal"></label>
                  <label>${t("settings.interval_tolerance")}
                    <input class="field" type="number" data-timing="interval_tolerance_min" min="0" max="60" step="1" inputmode="numeric"></label>
                  <label>${t("settings.day_tolerance")}
                    <input class="field" type="number" data-timing="day_tolerance_d" min="0" max="7" step="1" inputmode="numeric"></label>
                </div>
              </div>
              <div class="panel need-admin">
                <h2>${t("settings.sound_title")}</h2>
                <div class="with-help" style="margin-bottom:6px">
                  <label class="toggle-row"><span class="switch"><input type="checkbox" id="alarmMode"><span></span></span>${t("settings.alarm_toggle")}</label>
                  ${this._helpButton("alarm")}
                </div>
                ${this._helpBubble("alarm")}
                <div class="sound-row"><span class="with-help"><span class="lbl">Android</span>${this._helpButton("android_sound")}</span><span class="val">${t("settings.sound_android_value")}</span></div>
                ${this._helpBubble("android_sound", { channel: "Dosary" })}
                <div class="sound-row" style="border-bottom:0"><span class="with-help"><span class="lbl">iPhone</span>${this._helpButton("ios_sound")}</span><span class="val">${t("settings.sound_ios_value")}</span></div>
                ${this._helpBubble("ios_sound")}
                <div class="add-row" style="margin-top:4px">
                  <input class="field" id="iosSound" placeholder="${t("settings.sound_placeholder")}" autocomplete="off" autocapitalize="off" spellcheck="false">
                  <button class="btn quiet" id="saveIosSound">${t("settings.save")}</button>
                </div>
              </div>
            </div>
          </div>
          <div class="panel meds-panel" id="sub-meds" hidden>
            <h2 class="with-help"><span>${t("settings.medications_title")}</span>${this._helpButton("limits")}</h2>
            ${this._helpBubble("limits")}
            <div class="add-med need-meds">
              <input class="field" id="addMedName" placeholder="${t("settings.new_medication")}" autocomplete="off">
              <div class="med-limits">
                <label>${t("settings.min_interval")}
                  <input class="field" type="number" id="addMedMin" min="0" max="168" step="0.5" inputmode="decimal" placeholder="${t("settings.no_limit")}"></label>
                <label>${t("settings.max_per_day")}
                  <input class="field" type="number" id="addMedMax" min="0" max="50" step="1" inputmode="numeric" placeholder="${t("settings.no_limit")}"></label>
              </div>
              <div id="addMedColor"></div>
              <label class="notes-field">${t("settings.med_notes")}
                <textarea class="field" rows="2" maxlength="300" id="addMedNotes"></textarea></label>
              <div id="addMedPosology">${this._posologyEditor([], "")}</div>
              <button class="btn quiet" id="addMed">${t("settings.add")}</button>
            </div>
            <input class="field" id="medSearch" type="search" placeholder="${t("meds.search")}" autocomplete="off" hidden>
            <div id="medSettings"></div>
          </div>
          <div class="panel meds-panel" id="sub-people" hidden>
                <h2>${t("settings.people_title")}</h2>
                <div id="peopleSettings"></div>
                <div class="add-row need-admin">
                  <input class="field" id="addPersonName" placeholder="${t("settings.new_person")}" autocomplete="off">
                  <button class="btn quiet" id="addPerson">${t("settings.add")}</button>
                </div>
          </div>
          <div class="panel meds-panel need-admin" id="sub-users" hidden>
            <h2 class="with-help"><span>${t("settings.users_title")}</span>${this._helpButton("users")}</h2>
            ${this._helpBubble("users")}
            <div id="usersSettings"></div>
          </div>
        </section>
      </main>
      <div class="sheet-scrim" id="sheet" hidden>
        <div class="sheet" id="sheetBody" role="dialog" aria-modal="true" aria-labelledby="sheetTitle">
          <div class="sheet-head"><h2 id="sheetTitle"></h2><button class="round-btn" id="sheetClose" aria-label="${t("layout.close")}">×</button></div>
        </div>
      </div>
      <input type="file" id="photoFile" accept="image/*" hidden>
      <div class="scrim" id="cropScrim" hidden>
        <div class="dialog crop" role="dialog" aria-modal="true" aria-labelledby="cropTitle">
          <h2 id="cropTitle">${t("crop.title")}</h2>
          <canvas id="cropCanvas" width="600" height="600" aria-label="${t("crop.title")}"></canvas>
          <label class="crop-zoom"><span>${t("crop.zoom")}</span><input type="range" id="cropZoom" min="1" max="4" step="0.01" value="1"></label>
          <p class="sub crop-hint">${t("crop.hint")}</p>
          <div class="buttons">
            <button class="btn quiet" id="cropCancel">${t("dialog.cancel")}</button>
            <button class="btn" id="cropOk">${t("crop.ok")}</button>
          </div>
        </div>
      </div>
      <div class="scrim" id="dialog" hidden>
        <div class="dialog" role="alertdialog" aria-modal="true" aria-labelledby="dialogText">
          <p id="dialogText"></p>
          <div class="buttons">
            <button class="btn quiet" id="dialogCancel">${t("dialog.cancel")}</button>
            <button class="btn" id="dialogOk"></button>
          </div>
        </div>
      </div>
      <div class="toast" id="toast" role="status" aria-live="polite"></div>
    `;
  }

  _helpButton(key) {
    return `<button class="help" type="button" data-help="${key}" aria-expanded="false" aria-controls="help-${key}" aria-label="${esc(this.t("help.label"))}">?</button>`;
  }

  _helpBubble(key, values) {
    return `<div class="bubble" id="help-${key}" role="note" hidden>${esc(this.t(`help.${key}`, values))}</div>`;
  }

  _toggleHelp(btn) {
    const bubble = this.$(`help-${btn.dataset.help}`);
    if (!bubble) return;
    const open = bubble.hidden;
    bubble.hidden = !open;
    btn.setAttribute("aria-expanded", String(open));
  }

  _buildNoAccess() {
    this._noAccess = true;
    this._built = false;
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <div class="no-access" role="status">
        <img src="${new URL("./logo.png", import.meta.url)}" alt="" width="64" height="64">
        <h1>${esc(this.t("access.title"))}</h1>
        <p>${esc(this.t("access.text"))}</p>
      </div>`;
  }

  _build() {
    const root = this.shadowRoot;
    root.innerHTML = `<style>${STYLE}${LAYOUT_STYLE}</style>${this._html()}`;
    this._built = true;
    this._settingsSig = "";
    this._checkVersion(this._serverVersion);
    this._applyPerms();
    this.$("menu").hidden = !this._narrow;

    this.$("menu").addEventListener("click", () => this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })));
    this.$("refresh").addEventListener("click", () => this._load().then(() => this._toast(this.t("toast.refreshed"))));
    root.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => this._tab(b.dataset.tab)));

    this.$("personChips").addEventListener("click", (e) => this._onPersonChip(e));
    this.$("medChips").addEventListener("click", (e) => this._onMedChip(e));
    this.$("newPerson").addEventListener("input", () => this._afterChoice(false));
    this.$("newMed").addEventListener("input", () => this._afterChoice(true));
    this.$("amount").addEventListener("input", () => { this._form.amount = this.$("amount").value.trim(); this._syncUnitLabels(); this._form.doseTouched = true; this._form.suggested = false; this._renderDoseHint(); this._renderTicket(); });
    this.$("unit").addEventListener("change", () => { this._form.unit = this.$("unit").value; this._form.doseTouched = true; this._renderTicket(); });
    this.$("recent").addEventListener("click", (e) => this._onRecentChip(e));
    this.$("whenBtn").addEventListener("click", () => this._toggleWhen());
    this.$("date").addEventListener("input", () => this._onWhenInput());
    this.$("time").addEventListener("input", () => this._onWhenInput());
    this.$("setNow").addEventListener("click", () => { this._form.whenTouched = false; this._renderWhen(); this._renderTicket(); });
    this.$("save").addEventListener("click", () => this._save());
    this.$("notes").addEventListener("input", () => { this._form.notes = this.$("notes").value; });
    ["input", "change", "click"].forEach((type) => this.$("formPanel").addEventListener(type, () => setTimeout(() => this._armFormIdle(), 0)));
    root.addEventListener("click", (e) => { const b = e.target.closest("button.help"); if (b) this._toggleHelp(b); });
    this.$("remindChange").addEventListener("click", () => this._toggleRemindChange());
    this.$("remindOn").addEventListener("change", () => { this._form.remindOn = this.$("remindOn").checked; const ex = this._existingIntervalReminder(); if (this._form.remindOn && ex && !this._form.remindEvery) this._form.remindEvery = String(ex.interval_h); this._renderRemind(); this._renderTicket(); if (this._form.remindOn && !this.$("remindEvery").value) this.$("remindEvery").focus(); });
    this.$("remindEvery").addEventListener("input", () => { this._form.remindEvery = this.$("remindEvery").value.trim(); this._renderTicket(); });
    this.$("remindDays").addEventListener("input", () => { this._form.remindDays = this.$("remindDays").value.trim(); this._renderTicket(); });
    this.$("cancelEdit").addEventListener("click", () => this._stopEdit());

    const onPerson = (e) => {
      const b = e.target.closest("button[data-filter]");
      if (!b) return;
      this._filter = b.dataset.filter;
      this._shown = PAGE;
      this._renderFilters();
      this._renderHistory();
    };
    this.$("filters").addEventListener("click", onPerson);
    this.$("filtersSide").addEventListener("click", onPerson);
    const onFilter = () => {
      this._hf = {
        med: this.$("fMed").value, status: this.$("fStatus").value, period: this.$("fPeriod").value,
        day: this.$("fDay").value, notes: this.$("fNotes").value.trim(),
      };
      if (this._hf.period === "day" && !this._hf.day) { this._hf.day = toDateStr(new Date()); this.$("fDay").value = this._hf.day; }
      this._shown = PAGE;
      this._renderHistory();
    };
    ["fMed", "fStatus", "fPeriod", "fDay"].forEach((id) => this.$(id).addEventListener("change", onFilter));
    this.$("fNotes").addEventListener("input", onFilter);
    const clear = () => {
      this._filter = "";
      ["fMed", "fStatus", "fPeriod", "fDay", "fNotes"].forEach((id) => { this.$(id).value = ""; });
      onFilter();
      this._renderFilters();
    };
    this.$("fClear").addEventListener("click", clear);
    this.$("fClearSide").addEventListener("click", clear);
    this.$("showMore").addEventListener("click", () => { this._shown += PAGE; this._renderHistory(); });
    this.$("openFilters").addEventListener("click", () => this._openPane("histSide"));
    this.$("exportBtn").addEventListener("click", (e) => { e.stopPropagation(); this._toggleExportMenu(); });
    this.$("exportMenu").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-export]");
      if (!b) return;
      this._toggleExportMenu(false);
      if (b.dataset.export === "pdf") this._exportPdf();
      else if (b.dataset.export === "xlsx") this._exportXlsx();
      else this._exportCsv();
    });
    this.shadowRoot.addEventListener("click", (e) => {
      if (!this.$("exportMenu").hidden && !e.composedPath().includes(this.$("exportMenu"))) this._toggleExportMenu(false);
    });
    this.$("tab-history").addEventListener("click", (e) => { if (e.target.closest("[data-close-pane]")) this._closePanes(); });
    this.$("histScrim").addEventListener("click", () => this._closePanes());
    this.$("tab-history").addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      if (!this.$("exportMenu").hidden) { this._toggleExportMenu(false); this.$("exportBtn").focus(); } else this._closePanes();
    });
    this.$("history").addEventListener("click", (e) => {
      const row = e.target.closest("[data-entry]");
      if (row) this._selectEntry(row.dataset.entry);
    });
    this.$("histDetailBody").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-edit], button[data-del]");
      if (!b) return;
      if (b.dataset.edit) this._closePanes();
      this._onEntryAction(e);
    });
    this.$("todayList").addEventListener("click", (e) => this._onEntryAction(e));

    this.$("rModeChips").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-mode]");
      if (b) { this.$("rMode").value = b.dataset.mode; this._toggleMode(); }
    });
    this.$("rRepeatChips").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-repeat]");
      if (b) { this.$("rRepeat").value = b.dataset.repeat; this._syncRepeat(); }
    });
    this.$("rWeekdays").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-wd]");
      if (b) { b.setAttribute("aria-pressed", String(b.getAttribute("aria-pressed") !== "true")); this._renderRemPreview(); }
    });
    this.$("rNthWd").addEventListener("change", () => this._renderNthOptions());
    this.$("remPanel").addEventListener("input", (e) => {
      if (e.target.closest(".rep-box") && e.target.type === "number") this._renderRepeatUnits();
      if (e.target.closest(".rep-box")) {
        const radio = e.target.closest("label.radio")?.querySelector("input[type=radio]");
        if (radio && e.target !== radio) radio.checked = true;
      }
      this._renderRemPreview();
    });
    this.$("remPanel").addEventListener("change", () => this._renderRemPreview());
    this.$("addReminder").addEventListener("click", () => this._addReminder());
    this.$("cancelRem").addEventListener("click", () => { const editing = !!this._remEdit; this._clearReminderForm(); if (!editing || this._remOpen) this._openRemForm(false); });
    this.$("newRem").addEventListener("click", () => this._openRemForm(true));
    this.$("reminders").addEventListener("click", (e) => this._onReminderClick(e));
    this.$("reminders").addEventListener("change", (e) => this._onReminderChange(e));

    this.$("languageSeg").addEventListener("click", (e) => this._onLanguage(e));
    this.$("notifyList").addEventListener("change", () => this._saveNotify());
    this.$("testNotify").addEventListener("click", () => this._testNotify());
    this.$("saveIosSound").addEventListener("click", () => this._saveIosSound());
    this.$("alarmMode").addEventListener("change", async () => {
      const next = this._clone();
      next.alarm_mode = this.$("alarmMode").checked;
      await this._saveSettings(next, next.alarm_mode ? "toast.alarm_on" : "toast.alarm_off");
    });
    this.$("iosSound").addEventListener("keydown", (e) => { if (e.key === "Enter") this._saveIosSound(); });
    this.$("addMed").addEventListener("click", () => this._addSettingName("medication"));
    this.$("addPerson").addEventListener("click", () => this._addSettingName("person"));
    ["addMedName", "addMedMin", "addMedMax"].forEach((id) => this.$(id).addEventListener("keydown", (e) => { if (e.key === "Enter") this._addSettingName("medication"); }));
    this.$("addPersonName").addEventListener("keydown", (e) => { if (e.key === "Enter") this._addSettingName("person"); });
    this.$("medSettings").addEventListener("change", (e) => this._onMedSettingChange(e));
    this.$("sub-meds").addEventListener("click", (e) => { this._onColorClick(e); this._onPosologyClick(e); });
    this.$("addMedName").addEventListener("input", () => {
      const name = this.shadowRoot.querySelector("#addMedColor .color-preview .name");
      if (name) name.textContent = this.$("addMedName").value.trim() || this.t("settings.new_medication");
    });
    this.$("sub-meds").addEventListener("change", (e) => this._onPosologyChange(e));
    this.$("timingSettings").addEventListener("change", (e) => this._onTimingChange(e));
    this.$("medSearch").addEventListener("input", () => this._renderMeds());
    this.$("usersSettings").addEventListener("change", (e) => this._onPermChange(e));
    this.$("setSeg").addEventListener("click", (e) => { const b = e.target.closest("button[data-sub]"); if (b) { this._showSub(b.dataset.sub); window.scrollTo(0, 0); } });
    this.$("setMenu").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-sub]");
      if (!b) return;
      this._subMenu = false;
      this._showSub(b.dataset.sub);
      window.scrollTo(0, 0);
    });
    this.$("setBackBtn").addEventListener("click", () => { this._subMenu = true; this._showSub(); window.scrollTo(0, 0); });
    this.shadowRoot.addEventListener("click", (e) => this._closeEditOutside(e));
    this.shadowRoot.addEventListener("pointerover", (e) => { if (e.pointerType === "mouse") this._showTip(e.target.closest?.("[data-tip]")); });
    this.shadowRoot.addEventListener("pointerout", (e) => { if (!e.relatedTarget || e.relatedTarget.closest?.("[data-tip]") !== e.target.closest?.("[data-tip]")) this._showTip(null); });
    this.shadowRoot.addEventListener("pointerdown", () => this._showTip(null));
    window.addEventListener("scroll", () => this._showTip(null), { passive: true, capture: true });
    this.$("medSettings").addEventListener("click", (e) => {
      const open = e.target.closest("button[data-medopen]");
      if (open) {
        this._medOpen = same(this._medOpen || "", open.dataset.medopen) ? "" : open.dataset.medopen;
        this._renderMeds();
        const input = this._medOpen && this.$("medSettings").querySelector("input[data-medname]");
        if (input) input.focus();
        return;
      }
      this._onRemoveName(e);
    });
    const nameKeys = (e) => {
      const input = e.target.closest("input[data-medname], input[data-pname]");
      if (!input) return;
      if (e.key === "Enter") { e.preventDefault(); input.blur(); }
      if (e.key === "Escape") { input.value = input.dataset.medname || input.dataset.pname; input.blur(); }
    };
    this.$("medSettings").addEventListener("keydown", nameKeys);
    this.$("peopleSettings").addEventListener("keydown", nameKeys);
    this.$("peopleSettings").addEventListener("click", (e) => this._onPeopleClick(e));
    this.$("peopleSettings").addEventListener("change", (e) => this._onPeopleChange(e));
    this.$("photoFile").addEventListener("change", (e) => this._onPhotoFile(e));

    this.$("unit").innerHTML = UNITS.map((u) => [u, this._unit(u)]).sort((a, b) => a[1].localeCompare(b[1], this._locale)).map(([u, label]) => `<option value="${u}">${esc(label)}</option>`).join("");
    this._syncUnitLabels();
    this._formHome = this.$("formPanel").parentNode;
    this.$("home").addEventListener("click", (e) => this._onHomeClick(e));
    this.$("home").addEventListener("input", (e) => { if (e.target.id === "cNote" && this._c) this._c.note = e.target.value; });
    this.$("layoutSeg").addEventListener("click", (e) => this._onLayoutPick(e));
    this.$("accentSeg").addEventListener("click", (e) => this._onAccentPick(e));
    this.$("sheetClose").addEventListener("click", () => this._closeSheet());
    this.$("sheet").addEventListener("click", (e) => { if (e.target === this.$("sheet")) this._closeSheet(); });
    this.$("sheet").addEventListener("keydown", (e) => { if (e.key === "Escape") this._closeSheet(); });
    this._sheetOpen = false;
    this._tab(this._tabName, true);
    this._render();
    this._applyLayout();
  }

  _tab(name, keepScroll) {
    if (this._tabName === "reminders" && name !== "reminders") { this._clearReminderForm(); this._openRemForm(false); }
    this._tabName = name;
    this.classList.toggle("on-history", name === "history");
    this.shadowRoot.querySelectorAll("nav button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === name)));
    ["home", "log", "history", "reminders", "settings"].forEach((n) => { this.$(`tab-${n}`).hidden = n !== name; });
    if (name === "settings") {
      if (!keepScroll) { this._subMenu = true; this._sub = "general"; }
      this._renderNotify();
      this._showSub();
    }
    if (!keepScroll) window.scrollTo(0, 0);
  }

  _render() {
    if (!this._built) return;
    this._renderLog();
    this._renderToday();
    this._renderUpcoming();
    this._renderFilters();
    this._renderHistFilters();
    this._renderHistory();
    this._renderReminderSelects();
    this._renderReminders();
    this._renderHome();
    const sig = JSON.stringify([this._settings.medications, this._settings.people, this._settings.notify, this._settings.ios_sound, this._me && this._me.language, this._settings.alarm_mode, this._settings.person_info, this._profiles]);
    const active = this.shadowRoot.activeElement;
    const typing = active && this.$("tab-settings").contains(active) && active.tagName === "INPUT" && active.type !== "checkbox";
    if (sig !== this._settingsSig && !typing) {
      this._settingsSig = sig;
      this._renderSettings();
    }
  }

  _person() { return this._form.newPerson ? this.$("newPerson").value.trim() : this._form.person; }
  _medication() { return this._form.newMedication ? this.$("newMed").value.trim() : this._form.medication; }

  _renderLog() {
    const f = this._form;
    this.$("formPanel").hidden = !this._can("log") && !f.editing;
    if (f.person && !this._people().some((p) => same(p, f.person)) && !f.editing) f.person = "";
    if (f.medication && !this._medNames().some((m) => same(m, f.medication)) && !f.editing) f.medication = "";
    const people = this._people();
    if (!people.length && !f.person) f.newPerson = true;
    if (!this._medNames().length && !f.medication) f.newMedication = true;

    this.$("personChips").innerHTML = people.map((p) => `
      <button class="chip person" data-person="${esc(p)}" aria-pressed="${!f.newPerson && same(p, f.person)}">
        ${this._av(p)}${esc(p)}
      </button>`).join("") +
      (this._can("admin") ? `<button class="chip ghost" data-person="${OTHER}" aria-pressed="${f.newPerson}">${esc(this.t("form.other_person"))}</button>` : "");
    this.$("newPerson").hidden = !f.newPerson;

    this.$("medChips").innerHTML = this._medNames().map((m) => `
      <button class="chip" data-med="${esc(m)}" aria-pressed="${!f.newMedication && same(m, f.medication)}">${this._mk(m)}${esc(m)}</button>`).join("") +
      (this._can("meds") ? `<button class="chip ghost" data-med="${OTHER}" aria-pressed="${f.newMedication}">${esc(this.t("form.other_medication"))}</button>` : "");
    this.$("newMed").hidden = !f.newMedication;
    this._renderMedNote();

    if (!f.doseTouched && !f.editing) this._suggestDose();
    if (this.shadowRoot.activeElement !== this.$("notes")) this.$("notes").value = f.notes;
    this.$("amount").value = f.amount;
    this.$("unit").value = f.unit;
    this._syncUnitLabels();
    this.$("formPanel").classList.toggle("is-editing", !!f.editing);
    this.$("editingText").textContent = this.t(f.status === "skipped" ? "form.editing_skipped" : "form.editing");
    if (this._sheetOpen) this.$("sheetTitle").textContent = this.t(f.editing ? (f.status === "skipped" ? "form.editing_skipped" : "form.editing") : "layout.log_dose");
    this.$("save").textContent = this.t(f.editing ? (f.status === "skipped" ? "form.save_taken" : "form.save_edit") : "form.save");
    this._renderLastDose();
    this._renderRecent();
    this._renderDoseHint();
    this._renderWhen();
    this._renderRemind();
    this._renderTicket();
  }

  _editedToast(data, person, medication) {
    const r = ((data && data.settings && data.settings.reminders) || [])
      .find((x) => x.mode === "interval" && x.enabled && same(x.person, person) && same(x.medication, medication));
    if (!r) return this.t("toast.updated");
    const saved = this._data;
    this._data = data;
    const due = this._nextDue(r);
    this._data = saved;
    return due ? this.t("toast.updated_next", { when: this._fmtWhen(due) }) : this.t("toast.updated");
  }

  _existingIntervalReminder() {
    const person = this._person(), medication = this._medication();
    if (!person || !medication) return null;
    return this._settings.reminders.find((r) => r.mode === "interval" && same(r.person, person) && same(r.medication, medication)) || null;
  }

  _remindersFor() {
    const person = this._person(), medication = this._medication();
    if (!person || !medication) return [];
    return this._settings.reminders.filter((r) => same(r.person, person) && same(r.medication, medication));
  }

  _remindState() {
    const list = this._remindersFor();
    const times = list.find((r) => r.mode === "times" && r.enabled);
    if (times) return { kind: "times", r: times };
    const interval = list.find((r) => r.mode === "interval" && r.enabled);
    if (interval) return { kind: "interval", r: interval };
    const off = list.find((r) => !r.enabled);
    if (off) return { kind: "off", r: off };
    return { kind: "none", r: null };
  }

  _toggleRemindChange() {
    const f = this._form;
    const { kind, r } = this._remindState();
    if (kind !== "interval") return;
    if (f.remindChange === r.id) {
      f.remindChange = "";
      f.remindOn = false;
      f.remindEvery = "";
      f.remindDays = "";
    } else {
      f.remindChange = r.id;
      f.remindOn = true;
      f.remindEvery = String(r.interval_h);
      const ends = r.ends_at ? parseTakenAt(r.ends_at) : null;
      f.remindDays = ends && ends > new Date() ? String(Math.max(1, Math.ceil((ends - new Date()) / 86400000))) : "";
    }
    this._renderRemind();
    this._renderTicket();
    if (f.remindChange) this.$("remindEvery").focus();
  }

  _remindValues() {
    const every = parseFloat(String(this._form.remindEvery).replace(",", "."));
    const days = parseFloat(String(this._form.remindDays).replace(",", "."));
    return { every, days, valid: every >= 0.25 && every <= 168 && days >= 0.25 && days <= 365 };
  }

  _renderRemind() {
    const f = this._form;
    const { kind, r } = this._remindState();
    const changing = kind === "interval" && f.remindChange === r.id;
    if (!changing && f.remindChange) { f.remindChange = ""; f.remindOn = false; f.remindEvery = ""; f.remindDays = ""; }
    if (kind === "times" || (kind === "interval" && !changing)) f.remindOn = false;
    this.$("remindStep").hidden = !!f.editing;
    this.$("remindToggleRow").hidden = kind === "times" || kind === "interval";
    const change = this.$("remindChange");
    change.hidden = kind !== "interval" || !!f.editing;
    change.innerHTML = changing ? `${X_SVG}<span>${esc(this.t("remind.keep"))}</span>` : `${EDIT_SVG}<span>${esc(this.t("remind.change"))}</span>`;
    this.$("remindOn").checked = f.remindOn;
    this.$("remindFields").hidden = !f.remindOn;
    if (this.shadowRoot.activeElement !== this.$("remindEvery")) this.$("remindEvery").value = f.remindEvery;
    if (this.shadowRoot.activeElement !== this.$("remindDays")) this.$("remindDays").value = f.remindDays;
    this._renderRemindHint();
  }

  _renderRemindHint() {
    const f = this._form;
    const hint = this.$("remindHint");
    const state = this._remindState();
    if (f.editing || state.kind === "none") { hint.textContent = ""; return; }
    if (state.kind === "times") { hint.textContent = this.t("remind.has_fixed", { when: this._timesText(state.r) }); return; }
    if (state.kind === "off") {
      hint.textContent = state.r.mode === "interval"
        ? this.t("remind.off_interval", { interval: this._fmtDuration(state.r.interval_h) })
        : this.t("remind.off_fixed", { when: this._timesText(state.r) });
      return;
    }
    const existing = state.r;
    const ends = existing.ends_at ? parseTakenAt(existing.ends_at) : null;
    const until = ends ? this.t("remind.until", { when: this._fmtWhen(ends) }) : "";
    const values = { interval: this._fmtDuration(existing.interval_h), until };
    if (f.remindOn) { hint.textContent = this.t("remind.replaces", values); return; }
    const d = this._whenDate();
    if (isNaN(d)) { hint.textContent = this.t("remind.existing", values); return; }
    const last = this._sorted().find((e) => same(e.person, existing.person) && same(e.medication, existing.medication));
    const next = last && parseTakenAt(last.taken_at) > d
      ? new Date(parseTakenAt(last.taken_at).getTime() + existing.interval_h * 3600000)
      : this._nextAfterDose(existing, d);
    hint.textContent = ends && next >= ends
      ? this.t("remind.existing_last", values)
      : this.t("remind.existing_next", { ...values, when: this._fmtWhen(next) });
  }

  _onPersonChip(e) {
    const b = e.target.closest("button[data-person]");
    if (!b) return;
    const v = b.dataset.person;
    if (v === OTHER) {
      this._form.newPerson = true;
      this._form.person = "";
    } else {
      this._form.newPerson = false;
      this._form.person = v;
    }
    this._form.doseTouched = !!this._form.editing;
    this._renderLog();
    if (v === OTHER) this.$("newPerson").focus();
  }

  _onMedChip(e) {
    const b = e.target.closest("button[data-med]");
    if (!b) return;
    const v = b.dataset.med;
    if (v === OTHER) {
      this._form.newMedication = true;
      this._form.medication = "";
    } else {
      this._form.newMedication = false;
      this._form.medication = v;
    }
    this._form.doseTouched = !!this._form.editing;
    this._renderLog();
    if (v === OTHER) this.$("newMed").focus();
  }

  _afterChoice(isMed) {
    this._renderMedNote();
    if ((isMed || this._form.posology || this._posologyFor(this._person(), this._medication())) && !this._form.doseTouched) {
      this._suggestDose();
      this.$("amount").value = this._form.amount;
      this.$("unit").value = this._form.unit;
      this._syncUnitLabels();
      this._renderRecent();
      this._renderDoseHint();
    }
    this._renderLastDose();
    this._renderTicket();
  }

  _medColor(medication) { return this._medInfo(medication)?.color || ""; }

  _mk(medication) {
    const c = this._medColor(medication);
    return c ? `<span class="mk" style="--mk:${c}" aria-hidden="true"></span>` : "";
  }

  _medStyle(medication) {
    const c = this._medColor(medication);
    return c ? ` style="--med:${c}"` : "";
  }

  _medInfo(medication) { return (this._settings.medications || []).find((m) => same(m.name, medication || "")) || null; }

  _posologyFor(person, medication) {
    const m = this._medInfo(medication);
    return (person && m && (m.posology || []).find((p) => same(p.person, person))) || null;
  }

  _suggestDose() {
    const person = this._person();
    const medication = this._medication();
    const f = this._form;
    f.suggested = false;
    f.posology = "";
    if (!medication) { f.amount = ""; return; }
    const pos = this._posologyFor(person, medication);
    if (pos) {
      f.amount = pos.amount;
      f.unit = pos.unit;
      f.suggested = true;
      f.posology = pos.person;
      return;
    }
    const withDose = this._sorted().filter((e) => e.dose_amount && same(e.medication, medication));
    const pick = withDose.find((e) => person && same(e.person, person)) || withDose[0];
    if (pick) {
      f.amount = pick.dose_amount;
      f.unit = pick.dose_unit || f.unit;
      f.suggested = true;
    } else {
      f.amount = "";
    }
  }

  _renderRecent() {
    const medication = this._medication();
    const box = this.$("recent");
    if (!medication) { box.innerHTML = ""; return; }
    const seen = new Set();
    const doses = [];
    for (const e of this._sorted()) {
      if (!e.dose_amount || !same(e.medication, medication)) continue;
      const key = `${e.dose_amount}|${e.dose_unit}`;
      if (seen.has(key)) continue;
      seen.add(key);
      doses.push(e);
      if (doses.length === 4) break;
    }
    if (doses.length < 2 && !(doses.length === 1 && (doses[0].dose_amount !== this._form.amount || doses[0].dose_unit !== this._form.unit))) {
      box.innerHTML = "";
      return;
    }
    box.innerHTML = `<span>${esc(this.t("form.recent_doses"))}</span>` + doses.map((e) => `
      <button class="chip small" data-amount="${esc(e.dose_amount)}" data-unit="${esc(e.dose_unit)}"
        aria-pressed="${e.dose_amount === this._form.amount && e.dose_unit === this._form.unit}">${esc(this._doseText(e.dose_amount, e.dose_unit))}</button>`).join("");
  }

  _onRecentChip(e) {
    const b = e.target.closest("button[data-amount]");
    if (!b) return;
    this._form.amount = b.dataset.amount;
    this._form.unit = b.dataset.unit;
    this._form.doseTouched = true;
    this._form.suggested = false;
    this.$("amount").value = this._form.amount;
    this.$("unit").value = this._form.unit;
    this._syncUnitLabels();
    this._renderRecent();
    this._renderDoseHint();
    this._renderTicket();
  }

  _renderMedNote() {
    const box = this.$("medNote");
    if (!box) return;
    const m = this._medInfo(this._medication());
    box.hidden = !(m && m.notes);
    box.innerHTML = m && m.notes ? `${NOTE_SVG}<span>${esc(m.notes)}</span>` : "";
    if (m && m.notes) box.title = m.notes;
  }

  _renderDoseHint() {
    const rec = this.$("recent");
    let hint = rec.querySelector(".suggested");
    if (this._form.suggested && this._form.amount) {
      if (!hint) {
        hint = document.createElement("span");
        hint.className = "suggested";
        rec.prepend(hint);
      }
      hint.textContent = this._form.posology ? this.t("form.posology_of", { person: this._form.posology }) : this.t("form.suggested");
      hint.style.flexBasis = "100%";
    } else if (hint) {
      hint.remove();
    }
  }

  _whenDate() {
    if (!this._form.whenTouched) return new Date();
    return new Date(`${this._form.date}T${this._form.time}`);
  }

  _renderWhen() {
    const f = this._form;
    if (!f.whenTouched) {
      const now = new Date();
      f.date = toDateStr(now);
      f.time = toTimeStr(now);
    }
    this.$("date").value = f.date;
    this.$("time").value = f.time;
    const d = this._whenDate();
    this.$("whenText").textContent = isNaN(d) ? "—" : (f.whenTouched ? this._fmtWhen(d) : this.t("form.now_at", { time: toTimeStr(d) }));
    this.$("whenEdit").hidden = !f.whenOpen;
    this.$("whenBtn").setAttribute("aria-expanded", String(f.whenOpen));
  }

  _toggleWhen() {
    this._form.whenOpen = !this._form.whenOpen;
    this._renderWhen();
    if (this._form.whenOpen) this.$("time").focus();
  }

  _onWhenInput() {
    this._form.date = this.$("date").value;
    this._form.time = this.$("time").value;
    this._form.whenTouched = true;
    this._renderWhen();
    this._renderLastDose();
    this._renderTicket();
  }

  _renderLastDose() {
    const el = this.$("lastDose");
    const person = this._person();
    const medication = this._medication();
    el.classList.remove("warn");
    if (!medication) { el.textContent = ""; return; }
    const last = this._taken().find((e) => same(e.medication, medication) && e.id !== this._form.editing && (!person || same(e.person, person)));
    if (!last) {
      el.textContent = person ? this.t("last.none_for", { medication, person }) : this.t("last.none");
      return;
    }
    const d = parseTakenAt(last.taken_at);
    const dose = last.dose_amount ? `, ${this._doseText(last.dose_amount, last.dose_unit)}` : "";
    const label = person ? this.t("last.label_for", { person }) : this.t("last.label");
    el.textContent = `${label}: ${this._ago(d)} (${this._fmtWhen(d)}${dose})`;
  }

  _renderTicket() {
    const person = this._person();
    const medication = this._medication();
    const d = this._whenDate();
    const s = this.$("sentence");
    if (!person || !medication) {
      s.innerHTML = `<span class="soft">${esc(this.t("summary.pick"))}</span>`;
    } else {
      const dose = this._form.amount && Number(this._form.amount.replace(",", ".")) > 0 ? ` ${this._doseText(this._form.amount.replace(",", "."), this._form.unit)}` : "";
      s.innerHTML = esc(this.t("summary.sentence", { medication: medication + dose, person, when: isNaN(d) ? "" : this._fmtWhen(d) }));
    }
    const extra = this.$("ticketExtra");
    const rv = this._remindValues();
    if (this._form.remindOn && !this._form.editing && person && medication && rv.valid && !isNaN(d) && this._remindState().kind !== "times") {
      const end = new Date(d.getTime() + rv.days * 86400000);
      extra.textContent = this.t("remind.summary", { interval: this._fmtDuration(rv.every), when: this._fmtWhen(end) });
    } else {
      extra.textContent = "";
    }
    this._renderRemindHint();
    const warning = person && medication && !isNaN(d) ? this._doseWarning(person, medication, d) : "";
    this.$("notice").textContent = warning;
    this.$("save").disabled = this._busy || !this._formValid();
  }

  _formFilled() {
    const f = this._form;
    return !!(f.editing || f.person || f.medication || f.amount || f.notes || f.whenTouched || f.remindOn);
  }

  _armFormIdle() {
    clearTimeout(this._idleTimer);
    if (!this._formFilled()) return;
    this._idleTimer = setTimeout(() => {
      if (this._busy || !this._formFilled()) return;
      if (this._form.editing) { this._stopEdit(); return; }
      this._resetForm();
      this.$("notes").value = "";
      if (this._sheetOpen) this._closeSheet(true);
      this._renderLog();
    }, this._formIdleMs || FORM_IDLE_MS);
  }

  _formValid() {
    const f = this._form;
    if (!this._person() || !this._medication() || isNaN(this._whenDate())) return false;
    const amount = (f.amount || "").replace(",", ".");
    if (amount && !(Number(amount) > 0)) return false;
    if (f.remindOn && !f.editing && !this._remindValues().valid) return false;
    return true;
  }

  _doseWarning(person, medication, when) {
    const cfg = this._medCfg(medication);
    if (!cfg) return "";
    const doses = this._data.entries
      .filter((e) => (e.status || "taken") !== "skipped" && e.id !== this._form.editing && same(e.person, person) && same(e.medication, medication))
      .map((e) => parseTakenAt(e.taken_at));
    const msgs = [];
    if (cfg.min_interval_h > 0) {
      const minMs = cfg.min_interval_h * 3600000;
      const close = doses.filter((d) => Math.abs(when - d) < minMs).sort((a, b) => Math.abs(when - a) - Math.abs(when - b))[0];
      if (close) {
        msgs.push(this.t("warn.interval", {
          person, medication, when: this._fmtWhen(close),
          gap: this._fmtDuration(Math.abs(when - close) / 3600000), min: this._fmtDuration(cfg.min_interval_h),
        }));
      }
    }
    if (cfg.max_per_day > 0) {
      const count = doses.filter((d) => d <= when && when - d < 86400000).length + 1;
      if (count > cfg.max_per_day) msgs.push(this.t("warn.max", { person, medication, count, max: cfg.max_per_day }));
    }
    return msgs.join(" ");
  }

  async _save() {
    if (this._busy || !this._formValid()) return;
    const person = this._person();
    const medication = this._medication();
    if (!person) { this._toast(this.t("toast.need_person")); return; }
    if (!medication) { this._toast(this.t("toast.need_medication")); return; }
    const d = this._whenDate();
    if (isNaN(d)) { this._toast(this.t("toast.need_when")); return; }
    const amount = this._form.amount.replace(",", ".");
    if (amount && !(Number(amount) > 0)) { this._toast(this.t("toast.bad_dose")); return; }

    const rv = this._remindValues();
    if (this._form.remindOn && !this._form.editing && !rv.valid) { this._toast(this.t("toast.bad_reminder")); return; }
    const warning = this._doseWarning(person, medication, d);
    if (warning && !(await this._confirm(`${warning}\n\n${this.t("warn.continue")}`, this.t("dialog.log_anyway")))) return;

    const body = {
      person, medication, taken_at: `${toDateStr(d)} ${toTimeStr(d)}`,
      dose_amount: amount, dose_unit: amount ? this._form.unit : "",
      notes: this._form.notes.trim(), status: "taken",
    };
    const withReminder = this._form.remindOn && !this._form.editing && this._remindState().kind !== "times";
    if (withReminder) body.reminder = { interval_h: rv.every, days: rv.days };
    this._busy = true;
    this.$("save").disabled = true;
    const newPerson = !this._settings.people.some((p) => same(p, person));
    try {
      const editing = this._form.editing;
      const data = editing
        ? await this._api("PUT", `entries/${encodeURIComponent(editing)}`, body)
        : await this._api("POST", "entries", body);
      this._toast(editing ? this._editedToast(data, person, medication) : this.t(withReminder ? "toast.logged_with_reminder" : "toast.logged", { medication, person, time: toTimeStr(d) }));
      this._resetForm();
      this._form.person = "";
      this._form.medication = "";
      this._busy = false;
      if (this._sheetOpen) this._closeSheet(true);
      if (this._c && this._lay === "c") this._c = { step: 1 };
      this._apply(data);
      if (newPerson) this._offerProfile(person);
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    } finally {
      this._busy = false;
      if (this._built) this._renderTicket();
    }
  }

  _startEdit(id) {
    const e = this._data.entries.find((x) => x.id === id);
    if (!e) return;
    const d = parseTakenAt(e.taken_at);
    this._form = {
      person: e.person, newPerson: false, medication: e.medication, newMedication: false,
      amount: e.dose_amount || "", unit: e.dose_unit || "mg", suggested: false, doseTouched: true,
      date: toDateStr(d), time: toTimeStr(d), whenTouched: true, whenOpen: true, editing: id,
      remindOn: false, remindEvery: "", remindDays: "", notes: e.notes || "", status: e.status || "taken",
    };
    if (!this._people().some((p) => same(p, e.person))) { this._form.newPerson = true; }
    if (!this._medNames().some((m) => same(m, e.medication))) { this._form.newMedication = true; }
    if (this._form.status === "skipped" && !this._form.amount) this._suggestDose();
    if (this._isNew()) { if (this._formInline()) this._tab("home", true); }
    else this._tab("log", true);
    this._renderLog();
    if (this._form.newPerson) this.$("newPerson").value = e.person;
    if (this._form.newMedication) this.$("newMed").value = e.medication;
    this._renderTicket();
    if (this._isNew()) this._openSheet();
    else this.$("formPanel").scrollIntoView({ behavior: "smooth", block: "start" });
    this._armFormIdle();
  }

  _stopEdit() {
    if (this._sheetOpen) { this._sheetOpen = false; this.$("sheet").hidden = true; this._placeForm(); }
    this._resetForm();
    this.$("notes").value = "";
    this._renderLog();
  }

  async _delete(id) {
    const e = this._data.entries.find((x) => x.id === id);
    if (!e) return;
    const when = this._fmtWhen(parseTakenAt(e.taken_at));
    const ok = await this._confirm(this.t("confirm.delete_entry", { medication: e.medication, person: e.person, when }), this.t("dialog.delete"), true);
    if (!ok) return;
    try {
      this._apply(await this._api("DELETE", `entries/${encodeURIComponent(id)}`));
      if (this._form.editing === id) this._stopEdit();
      this._toast(this.t("toast.deleted"));
    } catch (err) {
      this._toast(this.t("toast.not_deleted", { error: this._errMsg(err) }));
    }
  }

  _onEntryAction(e) {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.edit) this._startEdit(b.dataset.edit);
    if (b.dataset.del) this._delete(b.dataset.del);
  }

  _doseRow(e, withActions) {
    const d = parseTakenAt(e.taken_at);
    const skipped = e.status === "skipped";
    const dose = skipped
      ? `<span class="tag">${esc(this.t("history.skipped"))}</span>`
      : e.dose_amount ? ` <span class="amount">${esc(this._doseText(e.dose_amount, e.dose_unit))}</span>` : "";
    const note = e.notes ? `<div class="note">${esc(e.notes)}</div>` : "";
    const by = e.logged_by && !same(e.logged_by, e.person) ? `<span>${esc(this.t("history.logged_by", { name: e.logged_by }))}</span>` : "";
    const actions = withActions && this._canEdit(e) ? `<div class="actions">
        <button class="ibtn" data-edit="${esc(e.id)}" aria-label="${esc(this.t("history.edit"))}" data-tip="${esc(this.t("history.edit"))}">${EDIT_SVG}</button>
        <button class="ibtn danger" data-del="${esc(e.id)}" aria-label="${esc(this.t("history.delete"))}" data-tip="${esc(this.t("history.delete"))}">${TRASH_SVG}</button>
      </div>` : "<div></div>";
    return `<div class="dose${skipped ? " skipped" : ""}">
      <span class="t">${toTimeStr(d)}</span>
      <div class="what"><div class="name">${this._mk(e.medication)}<strong>${esc(e.medication)}</strong>${dose}</div>
        <div class="who">${this._av(e.person, "avatar sm")}<span>${esc(e.person)}</span>${by}</div>
        ${note}
      </div>
      ${actions}
    </div>`;
  }

  _renderToday() {
    const today = toDateStr(new Date());
    const list = this._sorted().filter((e) => e.taken_at.startsWith(today));
    this.$("todayList").innerHTML = list.length
      ? list.map((e) => this._doseRow(e, true)).join("")
      : `<div class="empty">${esc(this.t("today.empty"))}</div>`;
  }

  _override(r) {
    if (!r.next_at || !r.next_from) return null;
    const since = r.next_from;
    const dosed = this._data.entries.some((e) => same(e.person, r.person) && same(e.medication, r.medication) && e.taken_at >= since);
    return dosed ? null : parseTakenAt(r.next_at);
  }

  _weekdayName(i, style = "long") {
    const d = new Date(2024, 0, 1 + i);
    const name = d.toLocaleDateString(this._locale, { weekday: style === "long" ? "long" : "short" }).replace(/\.$/, "");
    if (style === "long") return name;
    const short = name.length > 3 ? name.slice(0, 3) : name;
    return style === "chip" ? short.charAt(0).toUpperCase() + short.slice(1) : short;
  }

  _ordinal(nth, weekday) {
    const alt = String(this.t("reminders.ord_alt_days")).split(",").includes(String(weekday));
    const key = nth === -1 ? "last" : String(nth);
    return this.t(`reminders.ord_${key}${alt ? "_alt" : ""}`);
  }

  _repeatText(r) {
    if (r.mode !== "times") return "";
    const n = r.every || 1;
    switch (r.repeat || "daily") {
      case "days": return n > 1 ? this.t("reminders.repeat_every_days", { n }) : "";
      case "weekdays": {
        const names = (r.weekdays || []).map((w) => this._weekdayName(w, "short")).join(", ");
        return n > 1 ? `${names}, ${this.t("reminders.repeat_every_weeks", { n })}` : names;
      }
      case "monthly": {
        const what = r.month_mode === "nth"
          ? this.t("reminders.repeat_month_nth", { ord: this._ordinal(r.nth, r.nth_weekday), weekday: this._weekdayName(r.nth_weekday || 0) })
          : this.t("reminders.repeat_month_day", { day: r.month_day || 1 });
        return n > 1 ? `${what}, ${this.t("reminders.repeat_every_months", { n })}` : `${what} ${this.t("reminders.repeat_each_month")}`;
      }
      default: return "";
    }
  }

  _timesText(r) {
    const base = this.t("reminders.at", { times: (r.times || []).join(", ") });
    const extra = this._repeatText(r);
    return extra ? `${base} · ${extra}` : base;
  }

  _multiDay(r) { return r.mode === "times" && (r.repeat || "daily") !== "daily"; }

  _occursOn(r, day) {
    if (r.mode !== "times") return true;
    const d = new Date(day); d.setHours(0, 0, 0, 0);
    const start = r.starts_on ? new Date(`${r.starts_on}T00:00`) : null;
    if (start && d < start) return false;
    const repeat = r.repeat || "daily";
    if (repeat === "daily" || !start) return true;
    const every = Math.max(1, r.every || 1);
    const days = Math.round((d - start) / 86400000);
    const wd = (x) => (x.getDay() + 6) % 7;
    if (repeat === "days") return days % every === 0;
    if (repeat === "weekdays") return (r.weekdays || []).includes(wd(d)) && Math.floor((days + wd(start)) / 7) % every === 0;
    if (repeat === "monthly") {
      const months = (d.getFullYear() - start.getFullYear()) * 12 + d.getMonth() - start.getMonth();
      if (months % every) return false;
      const last = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
      if (r.month_mode === "nth") {
        if (wd(d) !== (r.nth_weekday || 0)) return false;
        return r.nth === -1 ? d.getDate() + 7 > last : Math.floor((d.getDate() - 1) / 7) + 1 === (r.nth || 1);
      }
      return d.getDate() === Math.min(r.month_day || 1, last);
    }
    return true;
  }

  _timesOn(r, day) {
    return [...(r.times || [])].sort().map((tm) => {
      const [hh, mm] = tm.split(":").map(Number);
      const d = new Date(day); d.setHours(hh, mm, 0, 0);
      return d;
    });
  }

  _prevDue(r, due) {
    for (let back = 0; back < 800; back++) {
      const day = new Date(due); day.setHours(12, 0, 0, 0); day.setDate(day.getDate() - back);
      if (!this._occursOn(r, day)) continue;
      const before = this._timesOn(r, day).filter((d) => d < due);
      if (before.length) return before[before.length - 1];
    }
    return null;
  }

  _takenFrom(r, due) {
    const win = this._windowH(r) * 3600000;
    if (!this._multiDay(r)) return new Date(due.getTime() - win);
    let lower = due.getTime() - Math.max(win, this._timing().day_tolerance_d * 86400000);
    const prev = this._prevDue(r, due);
    if (prev && prev.getTime() + (due - prev) / 2 > lower) lower = prev.getTime() + (due - prev) / 2;
    return new Date(lower);
  }

  _upcomingDates(r, from, count, limitDays = 800) {
    const out = [];
    for (let off = 0; off < limitDays && out.length < count; off++) {
      const day = new Date(from); day.setHours(12, 0, 0, 0); day.setDate(day.getDate() + off);
      if (!this._occursOn(r, day)) continue;
      for (const d of this._timesOn(r, day)) if (d > from && out.length < count) out.push(d);
    }
    return out;
  }

  _nextDue(r, keepSkipped = false) {
    const now = new Date();
    const mine = this._mySkip(r);
    const skipped = (d) => !keepSkipped && mine && toTakenAt(d) === mine;
    if (!r.enabled) return null;
    const moved = this._override(r);
    if (moved && moved > now && !skipped(moved)) return moved;
    const replaced = (d) => moved && parseTakenAt(r.next_from) <= d && d <= moved;
    if (r.until && toDateStr(now) > r.until) return null;
    if (r.mode === "interval") {
      const step = r.interval_h * 3600000;
      let due = moved ? new Date(moved.getTime() + step) : this._nextAfterDose(r);
      if (!due) return null;
      while (due <= now || skipped(due) || replaced(due)) due = new Date(due.getTime() + step);
      if (r.ends_at && due > parseTakenAt(r.ends_at)) return null;
      return due;
    }
    for (let off = 0; off < (this._multiDay(r) ? 800 : 3); off++) {
      const day = new Date(now); day.setHours(12, 0, 0, 0); day.setDate(day.getDate() + off);
      if (!this._occursOn(r, day)) continue;
      for (const d of this._timesOn(r, day)) {
        if (r.ends_at && d > parseTakenAt(r.ends_at)) return null;
        if (d > now && !skipped(d) && !replaced(d) && (!r.until || toDateStr(d) <= r.until)) return d;
      }
    }
    return null;
  }

  _windowH(r) {
    const timing = this._timing();
    return r.mode === "interval" ? timing.interval_window_h : timing.fixed_window_h;
  }

  _dosedBetween(r, from, to) {
    const a = toTakenAt(from), b = toTakenAt(to);
    return this._data.entries.some((e) => same(e.person, r.person) && same(e.medication, r.medication) && e.taken_at >= a && e.taken_at <= b);
  }

  _lateDue(r) {
    if (!r.enabled) return null;
    const now = new Date();
    const win = this._windowH(r) * 3600000;
    const mine = this._mySkip(r);
    const ok = (d) => d && d <= now && now - d < win && !(mine && toTakenAt(d) === mine)
      && (!r.ends_at || d <= parseTakenAt(r.ends_at)) && (!r.until || toDateStr(d) <= r.until);
    const moved = this._override(r);
    if (moved) return ok(moved) ? moved : null;
    if (r.mode === "interval") {
      const due = this._nextAfterDose(r);
      return ok(due) ? due : null;
    }
    const found = [];
    for (const off of [-1, 0]) {
      const day = new Date(now); day.setHours(12, 0, 0, 0); day.setDate(day.getDate() + off);
      if (!this._occursOn(r, day)) continue;
      for (const d of this._timesOn(r, day)) {
        if (ok(d) && !this._dosedBetween(r, this._takenFrom(r, d), now)) found.push(d);
      }
    }
    return found.sort((a, b) => a - b)[0] || null;
  }

  _late() {
    return this._settings.reminders
      .map((r) => ({ r, due: this._lateDue(r), late: true }))
      .filter((x) => x.due)
      .sort((a, b) => a.due - b.due || byName(a.r.person, b.r.person));
  }

  _missedToday() {
    const now = new Date();
    const today = toDateStr(now);
    const out = [];
    for (const r of this._settings.reminders) {
      if (!r.enabled || r.mode === "interval") continue;
      const win = this._windowH(r) * 3600000;
      const multi = this._multiDay(r);
      const span = multi ? Math.max(win, this._timing().day_tolerance_d * 86400000) : win;
      const back = multi ? Math.ceil(span / 86400000) + 1 : 0;
      for (let off = -back; off <= 0; off++) {
        const day = new Date(now); day.setHours(12, 0, 0, 0); day.setDate(day.getDate() + off);
        if (!this._occursOn(r, day)) continue;
        for (const d of this._timesOn(r, day)) {
          const deadline = new Date(d.getTime() + span);
          if (multi ? toDateStr(deadline) !== today : toDateStr(d) !== today) continue;
          if (now < deadline) continue;
          if (r.starts_on && toDateStr(d) < r.starts_on) continue;
          const from = this._takenFrom(r, d);
          const before = toTakenAt(multi ? d : from);
          if (!this._data.entries.some((e) => same(e.person, r.person) && same(e.medication, r.medication) && e.taken_at < before)) continue;
          if (!this._dosedBetween(r, from, deadline)) out.push({ r, at: d, missed: true });
        }
      }
    }
    return out;
  }

  _renderUpcoming() {
    const items = [...this._late(), ...this._dueSoon(24)];
    this.$("upcomingList").innerHTML = items.length ? items.map(({ r, due, late }) => `
      <div class="upcoming${late ? " late" : ""}">
        <span class="t">${toTimeStr(due)}</span>
        <div>${this._mk(r.medication)}${esc(this.t("reminders.for", { medication: r.medication, person: r.person }))}
          ${late ? `<div class="d late-text">${esc(this.t("layout.late_for", { when: this._fmtDuration((Date.now() - due) / 3600000) }))}</div>`
            : this._daysAgo(due) !== 0 ? `<div class="d">${esc(this._dayLabel(due))}</div>` : ""}</div>
      </div>`).join("") : `<div class="empty">${esc(this.t("today.no_upcoming"))}</div>`;
  }

  _renderFilters() {
    const people = this._people();
    if (this._filter && !people.some((p) => same(p, this._filter))) this._filter = "";
    const html =
      `<button class="chip small" data-filter="" aria-pressed="${!this._filter}">${esc(this.t("history.all_people"))}</button>` +
      people.map((p) => `<button class="chip small person" data-filter="${esc(p)}" aria-pressed="${same(p, this._filter)}">
        ${this._av(p, "avatar sm")}${esc(p)}</button>`).join("");
    this.$("filters").innerHTML = html;
    this.$("filtersSide").innerHTML = html;
  }

  _toggleExportMenu(open) {
    const menu = this.$("exportMenu");
    const show = open === undefined ? menu.hidden : open;
    menu.hidden = !show;
    this.$("exportBtn").setAttribute("aria-expanded", String(show));
    if (show) menu.querySelector("button").focus();
  }

  _openPane(id) {
    this._closePanes(true);
    this.$(id).classList.add("open");
    this.$("histScrim").hidden = false;
    const close = this.$(id).querySelector(".pane-close");
    if (close && getComputedStyle(close).display !== "none") close.focus();
  }

  _closePanes(keepScrim) {
    ["histSide", "histDetail"].forEach((id) => this.$(id).classList.remove("open"));
    if (!keepScrim) this.$("histScrim").hidden = true;
  }

  _selectEntry(id) {
    this._detailId = id;
    this._renderHistory();
    if (!this._wide()) this._openPane("histDetail");
  }

  _renderDetail() {
    const e = this._detailId && this._data.entries.find((x) => x.id === this._detailId);
    const body = this.$("histDetailBody");
    if (!e) {
      this._detailId = "";
      this.$("histDetailTitle").textContent = this.t("history.details");
      body.innerHTML = `<p class="detail-empty">${esc(this.t("history.pick"))}</p>`;
      if (this.$("histDetail").classList.contains("open")) this._closePanes();
      return;
    }
    const d = parseTakenAt(e.taken_at);
    const skipped = e.status === "skipped";
    this.$("histDetailTitle").innerHTML = `${this._mk(e.medication)}${esc(e.medication)}`;
    const row = (label, value) => `<div class="kv"><span>${esc(label)}</span><span>${value}</span></div>`;
    body.innerHTML =
      row(this.t("csv.person"), `${this._av(e.person, "avatar sm")}${esc(e.person)}`) +
      row(this.t("history.when"), esc(`${this._dayLabel(d)}, ${toTimeStr(d)}`)) +
      row(this.t("csv.status"), skipped ? `<span class="tag">${esc(this.t("history.skipped"))}</span>` : esc(this.t("csv.status_taken"))) +
      (!skipped && e.dose_amount ? row(this.t("csv.dose"), esc(this._doseText(e.dose_amount, e.dose_unit))) : "") +
      this._gapDetail(e, row) +
      (this._medInfo(e.medication)?.notes
        ? row(this.t("history.med_notes"), esc(this._medInfo(e.medication).notes)) + row(this.t("history.entry_notes"), esc(e.notes || "—"))
        : e.notes ? row(this.t("csv.notes"), esc(e.notes)) : "") +
      (e.logged_by ? row(this.t("csv.logged_by"), esc(e.logged_by)) : "") +
      (this._canEdit(e) ? `<div class="detail-actions">
        <button class="btn" data-edit="${esc(e.id)}">${esc(this.t("history.edit"))}</button>
        <button class="btn quiet danger-text" data-del="${esc(e.id)}">${esc(this.t("history.delete"))}</button>
      </div>` : "");
  }

  _gapMap() {
    const key = this._data.entries;
    if (this._gapCache && this._gapCache.key === key && this._gapCache.n === key.length) return this._gapCache.map;
    const groups = new Map();
    for (const x of key) {
      if (x.status === "skipped") continue;
      const k = `${String(x.person).toLowerCase()}|${String(x.medication).toLowerCase()}`;
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(x);
    }
    const map = new Map();
    for (const list of groups.values()) {
      list.sort((a, b) => (a.taken_at < b.taken_at ? -1 : a.taken_at > b.taken_at ? 1 : String(a.id) < String(b.id) ? -1 : 1));
      list.forEach((x, i) => map.set(x.id, { prev: list[i - 1] || null, next: list[i + 1] || null }));
    }
    this._gapCache = { key, n: key.length, map };
    return map;
  }

  _gap(e) {
    const link = this._gapMap().get(e.id);
    if (!link) return null;
    const cfg = this._medCfg(e.medication) || {};
    const min = cfg.min_interval_h > 0 ? cfg.min_interval_h : 0;
    const hours = link.prev ? (parseTakenAt(e.taken_at) - parseTakenAt(link.prev.taken_at)) / 3600000 : null;
    return { ...link, hours, min, short: hours !== null && min > 0 && hours < min - 1e-9 };
  }

  _gapText(g) {
    if (!g) return "";
    return g.prev ? this._fmtGap(g.hours) : this.t("history.first_dose");
  }

  _whenShort(d) {
    const days = this._daysAgo(d);
    return days === 0 ? toTimeStr(d) : `${this._dayLabel(d).toLowerCase()}, ${toTimeStr(d)}`;
  }

  _gapCell(e) {
    const g = this._gap(e);
    if (!g) return `<span class="h-gap empty"></span>`;
    if (!g.prev) return `<span class="h-gap first"><span class="g-long">${esc(this.t("history.first_dose"))}</span><span class="g-short">${esc(this.t("history.first_short"))}</span></span>`;
    const gap = esc(this._fmtGap(g.hours));
    const prev = esc(this._whenShort(parseTakenAt(g.prev.taken_at)));
    const pill = g.short ? `<span class="gap-pill">${esc(this.t("history.min_gap", { min: this._fmtDuration(g.min) }))}</span>` : "";
    return `<span class="h-gap${g.short ? " short" : ""}"><span class="g-long"><b>${gap}</b> ${esc(this.t("history.since_prev_at", { when: prev }))}</span><span class="g-short"><b>${gap}</b></span>${pill}</span>`;
  }

  _gapDetail(e, row) {
    const g = this._gap(e);
    if (!g) return "";
    let out = "";
    if (g.prev) {
      const txt = `${this._fmtGapExact(g.hours)} (${this._whenShort(parseTakenAt(g.prev.taken_at))})${g.short ? ` · ${this.t("history.min_lower", { min: this._fmtDuration(g.min) })}` : ""}`;
      out += row(this.t("history.since_prev"), `<span class="${g.short ? "short-text" : ""}">${esc(txt)}</span>`);
    } else {
      out += row(this.t("history.since_prev"), esc(this.t("history.first_dose")));
    }
    if (g.next) {
      const nd = parseTakenAt(g.next.taken_at);
      out += row(this.t("history.next_dose"), esc(`${this._whenShort(nd)} · ${this.t("history.later", { gap: this._fmtGapExact((nd - parseTakenAt(e.taken_at)) / 3600000) })}`));
    } else {
      const planned = this._plannedAfter(e, g);
      out += row(this.t("history.next_planned"), esc(planned));
    }
    return out;
  }

  _plannedAfter(e, g) {
    const r = this._settings.reminders.find((x) => x.enabled && same(x.person, e.person) && same(x.medication, e.medication));
    const due = r && (this._lateDue(r) || this._nextDue(r));
    if (due) return this._whenShort(due);
    if (g.min) return this.t("history.from_time", { when: this._whenShort(new Date(parseTakenAt(e.taken_at).getTime() + g.min * 3600000)) });
    return this.t("history.no_plan");
  }

  _historyRow(e) {
    const d = parseTakenAt(e.taken_at);
    const skipped = e.status === "skipped";
    const dose = skipped
      ? `<span class="tag">${esc(this.t("history.skipped"))}</span>`
      : e.dose_amount ? ` <span class="amount">${esc(this._doseText(e.dose_amount, e.dose_unit))}</span>` : "";
    return `<button class="h-row${skipped ? " skipped" : ""}${this._medColor(e.medication) ? " has-med" : ""}"${this._medStyle(e.medication)} data-entry="${esc(e.id)}" aria-current="${e.id === this._detailId}">
      <span class="h-t">${toTimeStr(d)}</span>
      <span class="h-med">${this._mk(e.medication)}<strong>${esc(e.medication)}</strong>${dose}</span>
      <span class="h-who">${this._av(e.person, "avatar sm")}<span>${esc(e.person)}</span></span>
      ${this._gapCell(e)}
      <span class="h-note">${esc(e.notes || "")}</span>
      <span class="h-chev">${CHEVRON_SVG}</span>
    </button>`;
  }

  _renderHistFilters() {
    const meds = [...new Set([...this._medNames(), ...this._data.entries.map((e) => e.medication)])].sort(byName);
    const sel = this.$("fMed");
    if (this._hf.med && !meds.some((m) => same(m, this._hf.med))) this._hf.med = "";
    sel.innerHTML = `<option value="">${esc(this.t("history.f_all_meds"))}</option>` + meds.map((m) => `<option value="${esc(m)}">${esc(m)}</option>`).join("");
    sel.value = this._hf.med;
    this.$("fStatus").value = this._hf.status;
    this.$("fPeriod").value = this._hf.period;
    this.$("fDay").value = this._hf.day;
    if (this.shadowRoot.activeElement !== this.$("fNotes")) this.$("fNotes").value = this._hf.notes;
  }

  _filtered() {
    const f = this._hf;
    let from = "", to = "";
    const day = (offset) => { const d = new Date(); d.setDate(d.getDate() + offset); return toDateStr(d); };
    if (f.period === "today") from = to = day(0);
    else if (f.period === "yesterday") from = to = day(-1);
    else if (f.period === "7") from = day(-6);
    else if (f.period === "30") from = day(-29);
    else if (f.period === "day" && f.day) from = to = f.day;
    const notes = f.notes.toLocaleLowerCase();
    return this._sorted().filter((e) => {
      const date = e.taken_at.slice(0, 10);
      const status = e.status === "skipped" ? "skipped" : "taken";
      return (!this._filter || same(e.person, this._filter))
        && (!f.med || same(e.medication, f.med))
        && (!f.status || status === f.status)
        && (!from || date >= from) && (!to || date <= to)
        && (!notes || String(e.notes || "").toLocaleLowerCase().includes(notes));
    });
  }

  _renderHistory() {
    const box = this.$("history");
    this.$("fDayField").hidden = this._hf.period !== "day";
    this.$("fPeriodField").classList.toggle("with-day", this._hf.period === "day");
    const extra = ["med", "status", "period", "notes"].filter((k) => this._hf[k]).length;
    const active = !!(this._filter || extra);
    const list = this._filtered();
    if (this._detailId && !list.some((e) => e.id === this._detailId)) this._detailId = "";
    this.$("fClear").hidden = !active;
    this.$("filterBadge").hidden = !extra;
    this.$("filterBadge").textContent = extra ? String(extra) : "";
    this.$("fDone").textContent = this.t("history.see", { n: list.length });
    this.$("histCount").textContent = this._data.entries.length
      ? this.t(list.length === 1 ? "history.count_one" : "history.count", { n: list.length })
      : "";
    if (!list.length) {
      box.innerHTML = `<div class="empty">${esc(this.t(this._data.entries.length ? "history.no_match" : "history.empty"))}</div>`;
      this.$("showMore").hidden = true;
      this._renderDetail();
      return;
    }
    let html = "", current = "";
    list.slice(0, this._shown).forEach((e) => {
      const label = this._dayLabel(parseTakenAt(e.taken_at));
      if (label !== current) { html += `<div class="day-head">${esc(label)}</div>`; current = label; }
      html += this._historyRow(e);
    });
    box.innerHTML = html;
    this.$("showMore").hidden = list.length <= this._shown;
    this._renderDetail();
  }

  _exportRows() {
    return this._filtered().map((e) => {
      const d = parseTakenAt(e.taken_at);
      const skipped = e.status === "skipped";
      const g = this._gap(e);
      return {
        e, d, skipped, short: !!(g && g.short),
        gap: g ? (g.prev ? this._fmtGap(g.hours) : this.t("history.first_short")) : "",
        dose: !skipped && e.dose_amount ? this._doseText(e.dose_amount, e.dose_unit) : "",
        status: this.t(skipped ? "csv.status_skipped" : "csv.status_taken"),
      };
    });
  }

  _exportCsv() {
    const rows = [["date", "time", "person", "medication", "dose", "unit", "status", "interval", "notes", "logged_by"].map((k) => this.t(`csv.${k}`))];
    this._exportRows().forEach(({ e, status, gap }) => {
      const [date, time] = e.taken_at.split(" ");
      rows.push([date, time, e.person, e.medication, e.dose_amount || "", e.dose_amount ? this._unit(e.dose_unit, e.dose_amount) : "", status, gap, e.notes || "", e.logged_by || ""]);
    });
    const cell = (c) => { const v = String(c); return /^[=+\-@\t\r]/.test(v) ? `'${v}` : v; };
    const csv = "\ufeff" + rows.map((r) => r.map((c) => `"${cell(c).replace(/"/g, '""')}"`).join(";")).join("\r\n");
    this._download(new Blob([csv], { type: "text/csv;charset=utf-8" }), "csv");
  }

  async _logoBytes() {
    try {
      const res = await fetch(new URL("./logo.png", import.meta.url));
      if (!res.ok) return null;
      return new Uint8Array(await res.arrayBuffer());
    } catch (err) {
      return null;
    }
  }

  async _logoJpeg(png) {
    if (!png) return null;
    try {
      const url = URL.createObjectURL(new Blob([png], { type: "image/png" }));
      const img = new Image();
      await new Promise((ok, fail) => { img.onload = ok; img.onerror = fail; img.src = url; });
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth; canvas.height = img.naturalHeight;
      const ctx = canvas.getContext("2d");
      ctx.fillStyle = "#FFFFFF"; ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0);
      URL.revokeObjectURL(url);
      const blob = await new Promise((ok) => canvas.toBlob(ok, "image/jpeg", 0.92));
      return blob ? { bytes: new Uint8Array(await blob.arrayBuffer()), width: canvas.width, height: canvas.height } : null;
    } catch (err) {
      return null;
    }
  }

  _exportedLine(count) {
    const now = new Date();
    return `${this.t("pdf.exported", { when: `${now.toLocaleDateString(this._locale)} ${toTimeStr(now)}` })} · ${this.t(count === 1 ? "history.count_one" : "history.count", { n: count })}`;
  }

  async _exportXlsx() {
    const list = this._exportRows();
    const serial = (d) => (Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(1899, 11, 30)) / 86400000;
    const tints = [];
    const medCell = (name) => {
      const c = this._medColor(name);
      if (!c) return name;
      if (!tints.includes(c)) tints.push(c);
      return { text: name, s: 8 + tints.indexOf(c) };
    };
    const rows = list.map(({ e, d, short, gap, status }) => {
      const amount = Number(String(e.dose_amount || "").replace(",", "."));
      return [
        { n: serial(d), s: 5 }, { n: (d.getHours() * 60 + d.getMinutes()) / 1440, s: 6 }, e.person, medCell(e.medication),
        e.dose_amount && Number.isFinite(amount) ? { n: amount } : e.dose_amount || "", e.dose_amount ? this._unit(e.dose_unit, e.dose_amount) : "",
        status, short ? { text: gap, s: 7 } : gap, e.notes || "", e.logged_by || "",
      ];
    });
    const blob = buildXlsx({
      sheet: this.t("history.title"),
      title: this.t("pdf.title"),
      lines: [this._exportedLine(list.length), this._filterSummary()],
      columns: [
        { label: this.t("csv.date"), width: 13 }, { label: this.t("csv.time"), width: 9 }, { label: this.t("csv.person"), width: 16 },
        { label: this.t("csv.medication"), width: 24 }, { label: this.t("csv.dose"), width: 9 }, { label: this.t("csv.unit"), width: 11 },
        { label: this.t("csv.status"), width: 14 }, { label: this.t("csv.interval"), width: 12 }, { label: this.t("csv.notes"), width: 36 },
        { label: this.t("csv.logged_by"), width: 16 },
      ],
      rows,
      tints,
      footer: this.t("pdf.footer"),
      logo: await this._logoBytes(),
    });
    this._download(blob, "xlsx");
  }

  _download(blob, ext) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${this.t("csv.filename")}-${toDateStr(new Date())}.${ext}`;
    this.shadowRoot.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  _filterSummary() {
    const f = this._hf;
    const parts = [];
    if (this._filter) parts.push(`${this.t("csv.person")}: ${this._filter}`);
    if (f.med) parts.push(`${this.t("history.f_medication")}: ${f.med}`);
    if (f.status) parts.push(`${this.t("history.f_status")}: ${this.t(f.status === "skipped" ? "history.f_skipped" : "history.f_taken")}`);
    if (f.period) {
      const sel = this.$("fPeriod");
      const label = f.period === "day" ? f.day : (sel.options[sel.selectedIndex] || {}).text || f.period;
      parts.push(`${this.t("history.f_period")}: ${label}`);
    }
    if (f.notes) parts.push(`${this.t("history.f_notes")}: ${f.notes}`);
    return parts.length ? parts.join(" · ") : this.t("pdf.no_filters");
  }

  async _exportPdf() {
    const list = this._exportRows();
    const rows = list.map(({ e, d, short, gap, dose, status, skipped }) => [
      d.toLocaleDateString(this._locale), toTimeStr(d), e.person, { text: e.medication, bold: true, mark: this._medColor(e.medication) }, dose,
      skipped ? { text: status, color: "amber" } : status, short ? { text: gap, color: "amber" } : { text: gap, color: gap && !gap.match(/\d/) ? "muted" : "" },
      e.notes || "", e.logged_by || "",
    ]);
    const bytes = buildPdf({
      title: this.t("pdf.title"),
      subtitle: `${this._exportedLine(list.length)}\n${this._filterSummary()}`,
      columns: [
        { label: this.t("csv.date"), w: 9 }, { label: this.t("csv.time"), w: 6 }, { label: this.t("csv.person"), w: 10 },
        { label: this.t("csv.medication"), w: 15 }, { label: this.t("csv.dose"), w: 8 }, { label: this.t("csv.status"), w: 9 },
        { label: this.t("csv.interval"), w: 8 }, { label: this.t("csv.notes"), w: 22 }, { label: this.t("csv.logged_by"), w: 10 },
      ],
      rows,
      footer: (n, m) => this.t("pdf.page", { n, m }),
      footerLeft: this.t("pdf.footer"),
      logo: await this._logoJpeg(await this._logoBytes()),
    });
    this._download(new Blob([bytes], { type: "application/pdf" }), "pdf");
  }

  _renderReminderSelects() {
    const fill = (sel, names) => {
      const cur = sel.value;
      sel.innerHTML = `<option value="" disabled>${esc(this.t("form.choose"))}</option>` + names.map((n) => `<option value="${esc(n)}">${esc(n)}</option>`).join("");
      sel.value = names.includes(cur) ? cur : "";
      if (!sel.value) sel.selectedIndex = 0;
    };
    fill(this.$("rPerson"), this._people());
    fill(this.$("rMed"), this._medNames());
  }

  _toggleMode() {
    const times = this.$("rMode").value === "times";
    for (const b of this.$("rModeChips").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.mode === this.$("rMode").value));
    this.$("rTimesField").hidden = !times;
    this.$("rIntervalField").hidden = times;
    this.$("rRepeatField").hidden = !times;
    this._syncRepeat();
  }

  _syncRepeat() {
    const repeat = this.$("rRepeat").value;
    for (const b of this.$("rRepeatChips").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.repeat === repeat));
    this.$("rDaysBox").hidden = repeat !== "days";
    this.$("rWeekBox").hidden = repeat !== "weekdays";
    this.$("rMonthBox").hidden = repeat !== "monthly";
    this.$("rStartField").hidden = repeat === "daily";
    if (repeat !== "daily" && !this.$("rStart").value) this.$("rStart").value = toDateStr(new Date());
    if (!this.$("rEveryDays").value) this.$("rEveryDays").value = "2";
    if (!this.$("rEveryWeeks").value) this.$("rEveryWeeks").value = "1";
    if (!this.$("rEveryMonths").value) this.$("rEveryMonths").value = "1";
    if (!this.$("rMonthDay").value) this.$("rMonthDay").value = String(new Date(`${this.$("rStart").value || toDateStr(new Date())}T12:00`).getDate());
    if (repeat === "weekdays" && !this.$("rWeekdays").querySelector('[aria-pressed="true"]')) {
      const wd = (new Date(`${this.$("rStart").value}T12:00`).getDay() + 6) % 7;
      this.$("rWeekdays").querySelector(`[data-wd="${wd}"]`).setAttribute("aria-pressed", "true");
    }
    this._renderNthOptions();
    this._renderRepeatUnits();
    this._renderRemPreview();
  }

  _renderNthOptions() {
    const wd = +this.$("rNthWd").value || 0;
    const sel = this.$("rNth");
    const cur = sel.value || "1";
    sel.innerHTML = [1, 2, 3, 4, -1].map((n) => `<option value="${n}">${esc(this._ordinal(n, wd))}</option>`).join("");
    sel.value = cur;
    const alt = String(this.t("reminders.ord_alt_days")).split(",").includes(String(wd));
    this.$("rNthPrefix").textContent = this.t(alt ? "reminders.on_nth_alt" : "reminders.on_nth");
  }

  _renderRepeatUnits() {
    const ids = { day: "rEveryDays", week: "rEveryWeeks", month: "rEveryMonths" };
    for (const span of this.$("remPanel").querySelectorAll("span[data-unit]")) {
      const n = parseInt(this.$(ids[span.dataset.unit]).value, 10);
      span.textContent = this.t(`reminders.unit_${span.dataset.unit}${n === 1 ? "_one" : "_many"}`);
    }
  }

  _repeatValues() {
    const repeat = this.$("rRepeat").value;
    const num = (id, lo, hi) => { const n = Number(this.$(id).value); return Number.isInteger(n) && n >= lo && n <= hi ? n : null; };
    const out = { repeat, every: 1, weekdays: [], month_mode: "day", month_day: 1, nth: 1, nth_weekday: 0, starts_on: repeat === "daily" ? "" : this.$("rStart").value };
    if (repeat === "daily") return out;
    if (!out.starts_on) return null;
    if (repeat === "days") out.every = num("rEveryDays", 1, 365);
    if (repeat === "weekdays") {
      out.every = num("rEveryWeeks", 1, 52);
      out.weekdays = [...this.$("rWeekdays").querySelectorAll('[aria-pressed="true"]')].map((b) => +b.dataset.wd);
      if (!out.weekdays.length) return null;
    }
    if (repeat === "monthly") {
      out.every = num("rEveryMonths", 1, 24);
      out.month_mode = this.$("remPanel").querySelector('input[name="rMonthMode"]:checked')?.value === "nth" ? "nth" : "day";
      out.month_day = out.month_mode === "day" ? num("rMonthDay", 1, 31) : 1;
      out.nth = +this.$("rNth").value || 1;
      out.nth_weekday = +this.$("rNthWd").value || 0;
      if (out.month_day === null) return null;
    }
    return out.every === null ? null : out;
  }

  _renderRemPreview() {
    const box = this.$("rPreview");
    if (!box) return;
    const times = this.$("rMode").value === "times" ? this._parseTimes(this.$("rTimes").value) : null;
    const rep = times && times.length ? this._repeatValues() : null;
    if (!rep || rep.repeat === "daily") { box.hidden = true; return; }
    const r = { mode: "times", times, ...rep };
    const endDate = this.$("rUntil").value;
    const end = endDate ? parseTakenAt(`${endDate} ${this.$("rUntilTime").value || DAY_END}`) : null;
    const dates = this._upcomingDates(r, new Date(), 3).filter((d) => !end || d <= end);
    const fmt = (d) => `${this._weekdayName((d.getDay() + 6) % 7, "short")} ${d.getDate()}/${d.getMonth() + 1} ${toTimeStr(d)}`;
    box.textContent = dates.length ? this.t("reminders.preview", { list: dates.map(fmt).join(" · ") }) : this.t("reminders.preview_none");
    box.hidden = false;
  }

  _parseTimes(text) {
    const parts = text.split(/[,;\s]+/).map((s) => s.trim()).filter(Boolean);
    const out = [];
    for (const p of parts) {
      const m = p.match(/^(\d{1,2})(?:[:hH.](\d{2}))?$/) || p.match(/^(\d{1,2})(\d{2})$/);
      if (!m) return null;
      const h = +m[1], mi = m[2] ? +m[2] : 0;
      if (h > 23 || mi > 59) return null;
      out.push(`${pad(h)}:${pad(mi)}`);
    }
    return [...new Set(out)].sort();
  }

  async _saveSettings(next, okKey) {
    try {
      this._apply(await this._api("PUT", "settings", next));
      if (okKey) this._toast(this.t(okKey));
      return true;
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
      return false;
    }
  }

  _clone() { return JSON.parse(JSON.stringify(this._settings)); }

  async _addReminder() {
    const person = this.$("rPerson").value;
    const medication = this.$("rMed").value;
    const mode = this.$("rMode").value;
    if (!person) { this._toast(this.t("toast.choose_person")); return; }
    if (!medication) { this._toast(this.t("toast.choose_medication")); return; }
    const editing = this._remEdit ? this._settings.reminders.find((x) => x.id === this._remEdit) : null;
    const endDate = this.$("rUntil").value || "";
    const endTime = this.$("rUntilTime").value || "";
    if (endTime && !endDate) { this._toast(this.t("toast.end_needs_date")); return; }
    const until = "";
    const endsAt = endDate ? `${endDate} ${endTime || DAY_END}` : "";
    const r = editing
      ? { ...editing, person, medication, mode, times: [], interval_h: 0 }
      : { id: Date.now().toString(36), person, medication, mode, enabled: true, until, ends_at: endsAt, times: [], interval_h: 0 };
    if (editing && `${endDate}|${endTime}` !== this._remUntilShown) {
      r.until = until;
      r.ends_at = endsAt;
    }
    const nextValue = editing ? this.$("rNext").value : "";
    if (editing && nextValue !== this._remNextShown) {
      if (!nextValue) {
        r.next_at = "";
        r.next_from = "";
      } else {
        const when = new Date(nextValue);
        if (!(when > new Date())) { this._toast(this.t("toast.next_in_past")); return; }
        r.next_at = toTakenAt(when);
        r.next_from = toTakenAt(new Date());
      }
    }
    if (mode === "times") {
      const times = this._parseTimes(this.$("rTimes").value);
      if (!times || !times.length) { this._toast(this.t("toast.bad_times")); return; }
      r.times = times;
      const repeat = this._repeatValues();
      if (!repeat) { this._toast(this.t(this.$("rRepeat").value === "weekdays" && !this.$("rWeekdays").querySelector('[aria-pressed="true"]') ? "toast.choose_weekdays" : "toast.bad_repeat")); return; }
      Object.assign(r, repeat);
    } else {
      const n = parseFloat(String(this.$("rInterval").value).replace(",", "."));
      if (!(n >= 0.25 && n <= 168)) { this._toast(this.t("toast.need_interval")); return; }
      r.interval_h = n;
    }
    const next = this._clone();
    if (editing) next.reminders = next.reminders.map((x) => (x.id === r.id ? r : x));
    else next.reminders.push(r);
    const okKey = editing ? "toast.reminder_updated" : this._settings.notify.length ? "toast.reminder_added" : "toast.reminder_added_no_notify";
    if (await this._saveSettings(next, okKey)) { this._endReminderEdit(); this._openRemForm(false); }
  }

  _startReminderEdit(id) {
    const r = this._settings.reminders.find((x) => x.id === id);
    if (!r) return;
    this._remEdit = id;
    this._renderReminderSelects();
    this.$("rPerson").value = r.person;
    this.$("rMed").value = r.medication;
    this.$("rMode").value = r.mode;
    this.$("rTimes").value = (r.times || []).join(", ");
    this.$("rInterval").value = r.interval_h || "";
    this._fillRepeat(r);
    const endDate = r.ends_at ? r.ends_at.slice(0, 10) : r.until || "";
    const endTime = r.ends_at && r.ends_at.slice(11, 16) !== DAY_END ? r.ends_at.slice(11, 16) : "";
    this._remUntilShown = `${endDate}|${endTime}`;
    this.$("rUntil").value = endDate;
    this.$("rUntilTime").value = endTime;
    const due = r.enabled ? this._nextDue(r, true) : null;
    this._remNextShown = due ? toTakenAt(due).replace(" ", "T") : "";
    this.$("rNext").value = this._remNextShown;
    this.$("rNextField").hidden = !r.enabled;
    this.$("remTitle").textContent = this.t("reminders.edit_title");
    this.$("addReminder").textContent = this.t("form.save_edit");
    this.$("cancelRem").hidden = false;
    this.$("remPanel").classList.add("editing");
    this._openRemForm(true, false);
    this._renderReminders();
    this.$("remPanel").scrollIntoView({ behavior: "smooth", block: "start" });
    this.$("rPerson").focus({ preventScroll: true });
  }

  _fillRepeat(r) {
    const repeat = r.mode === "times" ? r.repeat || "daily" : "daily";
    this.$("rRepeat").value = repeat;
    this.$("rStart").value = r.starts_on || "";
    this.$("rEveryDays").value = repeat === "days" ? String(r.every || 2) : "";
    this.$("rEveryWeeks").value = repeat === "weekdays" ? String(r.every || 1) : "";
    this.$("rEveryMonths").value = repeat === "monthly" ? String(r.every || 1) : "";
    for (const b of this.$("rWeekdays").querySelectorAll("button")) b.setAttribute("aria-pressed", String(repeat === "weekdays" && (r.weekdays || []).includes(+b.dataset.wd)));
    const nth = repeat === "monthly" && r.month_mode === "nth";
    this.$("remPanel").querySelector(`input[name="rMonthMode"][value="${nth ? "nth" : "day"}"]`).checked = true;
    this.$("rMonthDay").value = repeat === "monthly" && !nth ? String(r.month_day || 1) : "";
    this.$("rNthWd").value = String(nth ? r.nth_weekday || 0 : 0);
    this._renderNthOptions();
    this.$("rNth").value = String(nth ? r.nth || 1 : 1);
    this._toggleMode();
  }

  _openRemForm(open, focus = true) {
    this._remOpen = open;
    this.$("remPanel").classList.toggle("open", open);
    this.$("newRem").setAttribute("aria-expanded", String(open));
    this.$("cancelRem").hidden = !this._remEdit && !(open && this._remPhone());
    if (open && focus && this._remPhone()) {
      this.$("remPanel").scrollIntoView({ behavior: "smooth", block: "start" });
      this.$("rPerson").focus({ preventScroll: true });
    }
    if (!open && this._remPhone() && document.activeElement === this) this.$("newRem").focus({ preventScroll: true });
  }

  _remPhone() { return this.getBoundingClientRect().width < 760; }

  _endReminderEdit() {
    this._remEdit = "";
    this._remUntilShown = "";
    this._remNextShown = "";
    this.$("rNext").value = "";
    this.$("rNextField").hidden = true;
    this.$("rTimes").value = "";
    this.$("rInterval").value = "";
    this.$("rUntil").value = "";
    this.$("rUntilTime").value = "";
    this._fillRepeat({ mode: this.$("rMode").value });
    this.$("remTitle").textContent = this.t("reminders.new");
    this.$("addReminder").textContent = this.t("reminders.add");
    this.$("cancelRem").hidden = !(this._remOpen && this._remPhone());
    this.$("remPanel").classList.remove("editing");
    this._renderReminders();
  }

  _clearReminderForm() {
    if (this._remEdit) this._endReminderEdit();
    ["rTimes", "rInterval", "rUntil", "rUntilTime"].forEach((id) => { this.$(id).value = ""; });
    ["rPerson", "rMed"].forEach((id) => { this.$(id).selectedIndex = 0; });
    this.$("rMode").value = "times";
    this._fillRepeat({ mode: "times" });
  }

  _reminderStatus(r) {
    if (!r.enabled) return this.t("reminders.off");
    const now = new Date();
    if (r.until && toDateStr(now) > r.until) return this.t("reminders.ended");
    if (r.ends_at && now - parseTakenAt(r.ends_at) >= this._windowH(r) * 3600000) return this.t("reminders.ended");
    const due = this._nextDue(r);
    if (this._skipActive(r)) {
      const skippedAt = this._fmtWhen(parseTakenAt(this._mySkip(r)));
      return due ? this.t("reminders.skipped_next", { skipped: skippedAt, when: this._fmtWhen(due) }) : this.t("reminders.skipped", { skipped: skippedAt });
    }
    if (due) {
      const moved = this._override(r);
      const key = moved && toTakenAt(moved) === toTakenAt(due) ? "reminders.next_moved" : "reminders.next";
      return this.t(key, { when: this._fmtWhen(due) });
    }
    if (r.mode === "interval") {
      const last = this._sorted().find((e) => same(e.person, r.person) && same(e.medication, r.medication));
      return last ? this.t("reminders.overdue") : this.t("reminders.starts_after_first");
    }
    return this.t("reminders.ended");
  }

  _renderReminders() {
    const list = [...this._settings.reminders].sort((a, b) => byName(a.person, b.person) || byName(a.medication, b.medication));
    const box = this.$("reminders");
    if (!list.length) { box.innerHTML = `<div class="empty">${esc(this.t("reminders.empty"))}</div>`; return; }
    box.innerHTML = list.map((r) => {
      const schedule = r.mode === "times"
        ? this._timesText(r)
        : this.t("reminders.every", { interval: this._fmtDuration(r.interval_h) });
      const until = r.ends_at && r.ends_at.endsWith(DAY_END)
        ? `, ${this.t("reminders.until_short", { date: this._fmtShortDate(parseTakenAt(r.ends_at)) })}`
        : r.ends_at
        ? `, ${this.t("reminders.until_when", { when: this._fmtWhen(parseTakenAt(r.ends_at)) })}`
        : r.until ? `, ${this.t("reminders.until_short", { date: this._fmtShortDate(new Date(r.until + "T00:00")) })}` : "";
      return `<div class="rem ${r.enabled ? "" : "off"}${r.id === this._remEdit ? " editing" : ""}">
        <label class="switch"><input type="checkbox" data-toggle="${esc(r.id)}" ${r.enabled ? "checked" : ""} ${this._can("reminders") ? "" : "disabled"} aria-label="${esc(this.t("reminders.enabled"))}"><span></span></label>
        <div class="rem-body">
          <strong>${this._mk(r.medication)}${esc(this.t("reminders.for", { medication: r.medication, person: r.person }))}</strong>
          <span class="sub">${esc(schedule + until)}</span>
          <span class="sub">${esc(this._reminderStatus(r))}</span>
        </div>
        <div class="rem-actions">
          ${this._skipActive(r)
            ? `<button class="pill-btn" data-unskip="${esc(r.id)}">${BELL_SVG}<span>${esc(this.t("reminders.unskip"))}</span></button>`
            : r.enabled && this._nextDue(r) ? `<button class="pill-btn" data-skip="${esc(r.id)}">${BELL_OFF_SVG}<span>${esc(this.t("reminders.skip"))}</span></button>` : ""}
          ${this._override(r) && this._override(r) > new Date() ? `<button class="pill-btn need-reminders" data-resetnext="${esc(r.id)}">${RESET_SVG}<span>${esc(this.t("reminders.reset_next"))}</span></button>` : ""}
          <button class="pill-btn need-reminders" data-editrem="${esc(r.id)}">${EDIT_SVG}<span>${esc(this.t("history.edit"))}</span></button>
          <button class="pill-btn danger need-reminders" data-rmrem="${esc(r.id)}">${TRASH_SVG}<span>${esc(this.t("history.delete"))}</span></button>
        </div>
      </div>`;
    }).join("");
  }

  async _onReminderChange(e) {
    const cb = e.target.closest("input[data-toggle]");
    if (!cb) return;
    const next = this._clone();
    const r = next.reminders.find((x) => x.id === cb.dataset.toggle);
    if (!r) return;
    r.enabled = cb.checked;
    await this._saveSettings(next, r.enabled ? "toast.reminder_on" : "toast.reminder_off");
  }

  _mySkip(r) {
    const uid = this._hass && this._hass.user && this._hass.user.id;
    return (uid && r.skips && r.skips[uid]) || "";
  }

  _skipActive(r) {
    const mine = this._mySkip(r);
    if (!r.enabled || !mine) return false;
    const due = this._nextDue(r, true);
    return !!(due && toTakenAt(due) <= mine);
  }

  async _onReminderClick(e) {
    const s = e.target.closest("button[data-skip], button[data-unskip]");
    if (s) {
      const id = s.dataset.skip || s.dataset.unskip;
      const r = this._settings.reminders.find((x) => x.id === id);
      if (!r) return;
      const path = `reminders/${encodeURIComponent(id)}/skip`;
      try {
        if (s.dataset.skip) {
          const due = this._nextDue(r, true);
          if (!due) return;
          const res = await this._api("POST", path, { at: toTakenAt(due) });
          this._apply(res);
          this._toast(this.t("toast.reminder_skipped", { time: toTimeStr(due), devices: res.devices.join(", "), account: res.account }));
        } else {
          const res = await this._api("DELETE", path);
          this._apply(res);
          this._toast(this.t("toast.reminder_unskipped", { devices: res.devices.join(", ") || res.account, account: res.account }));
        }
      } catch (err) {
        this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
      }
      return;
    }
    const edit = e.target.closest("button[data-editrem]");
    if (edit) { this._startReminderEdit(edit.dataset.editrem); return; }
    const reset = e.target.closest("button[data-resetnext]");
    if (reset) {
      const next = this._clone();
      const r = next.reminders.find((x) => x.id === reset.dataset.resetnext);
      if (!r) return;
      r.next_at = "";
      r.next_from = "";
      await this._saveSettings(next, "toast.next_reset");
      return;
    }
    const b = e.target.closest("button[data-rmrem]");
    if (!b) return;
    const r = this._settings.reminders.find((x) => x.id === b.dataset.rmrem);
    if (!r) return;
    const ok = await this._confirm(this.t("confirm.delete_reminder", { medication: r.medication, person: r.person }), this.t("dialog.delete"), true);
    if (!ok) return;
    const next = this._clone();
    next.reminders = next.reminders.filter((x) => x.id !== r.id);
    if (await this._saveSettings(next, "toast.reminder_deleted") && this._remEdit === r.id) this._endReminderEdit();
  }

  _renderLanguage() {
    const current = (this._me && this._me.language) || "auto";
    const options = [["auto", this.t("settings.language_auto")], ...LANGUAGES.map((l) => [l, lookup(this._i18n[l], "meta.name") || l])];
    this.$("languageSeg").innerHTML = options.map(([v, label]) =>
      `<button data-lang="${v}" aria-pressed="${v === current}">${esc(label)}</button>`).join("");
  }

  async _onLanguage(e) {
    const b = e.target.closest("button[data-lang]");
    if (!b || b.getAttribute("aria-pressed") === "true") return;
    try {
      this._apply(await this._api("PUT", "language", { language: b.dataset.lang, detected: this._haLanguage() }));
      this._toast(this.t("toast.language_saved"));
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  }

  _notifyServices() {
    const svc = (this._hass.services && this._hass.services.notify) || {};
    return Object.keys(svc).filter((s) => !HIDDEN_NOTIFY.includes(s)).sort(byName);
  }

  _renderNotify() {
    const services = this._notifyServices();
    const chosen = this._settings.notify;
    const all = [...new Set([...services, ...chosen])].sort(byName);
    const targets = this._targets || {};
    const label = (s) => (targets[s] && targets[s].name) || (s.startsWith("mobile_app_") ? s.slice(11) : s).replace(/_/g, " ");
    const account = (s) => (targets[s] && targets[s].account ? this.t("settings.account", { name: targets[s].account }) : "");
    all.sort((a, b) => byName(label(a), label(b)));
    this.$("notifyList").innerHTML = all.length ? all.map((s) => `
      <label class="check${this._canTarget(s) ? "" : " locked"}"><input type="checkbox" value="${esc(s)}" ${chosen.includes(s) ? "checked" : ""} ${this._canTarget(s) ? "" : "disabled"}>
        <span class="target"><span>${esc(label(s))}${services.includes(s) ? "" : ` <span class="sub">${esc(this.t("settings.not_found"))}</span>`}</span>${account(s) ? `<span class="sub">${esc(account(s))}</span>` : ""}</span></label>`).join("")
      : `<div class="empty">${esc(this.t("settings.no_notify"))}</div>`;
    this.$("notifyHint").textContent = this.t(chosen.length ? "settings.notify_hint_event" : "settings.notify_hint_none");
  }

  async _saveNotify() {
    const next = this._clone();
    next.notify = [...this.$("notifyList").querySelectorAll("input:checked")].map((i) => i.value);
    if (await this._saveSettings(next, "toast.saved")) this._renderNotify();
  }

  async _testNotify() {
    try {
      const res = await this._api("POST", "test");
      const n = (res.sent_to || []).length;
      this._toast(n === 0 ? this.t("toast.test_sent_ha") : n === 1 ? this.t("toast.test_sent_one") : this.t("toast.test_sent_many", { n }));
    } catch (err) {
      this._toast(this.t("toast.failed", { error: this._errMsg(err) }));
    }
  }

  async _saveIosSound() {
    const v = this.$("iosSound").value.trim();
    if (v && !/^[A-Za-z0-9 ._()-]{1,100}$/.test(v)) { this._toast(this.t("toast.bad_filename")); return; }
    const next = this._clone();
    next.ios_sound = v;
    this.$("iosSound").blur();
    await this._saveSettings(next, v ? "toast.sound_saved" : "toast.sound_default");
  }

  _renderSettings() {
    this._renderUsers();
    this._renderLanguage();
    this._renderNotify();
    this.$("iosSound").value = this._settings.ios_sound || "";
    this.$("alarmMode").checked = this._settings.alarm_mode !== false;
    const timing = this._timing();
    this.shadowRoot.querySelectorAll("#timingSettings input[data-timing]").forEach((input) => {
      if (this.shadowRoot.activeElement !== input) input.value = String(timing[input.dataset.timing]);
    });
    const t = (k, v) => esc(this.t(k, v));
    this._renderMeds();
    this._renderPeople();
  }

  _can(p) {
    const perms = this._me && this._me.perms;
    if (!perms) return p !== "admin";
    return perms.includes("admin") || perms.includes(p);
  }

  _canEdit(e) {
    if (this._can("history")) return true;
    const me = this._hass && this._hass.user && this._hass.user.name;
    return this._can("log") && !!me && e.logged_by === me;
  }

  _canTarget(service) {
    if (this._can("admin")) return true;
    const t = (this._targets || {})[service];
    return this._can("alerts") && !!t && !!this._me && t.user_id === this._me.id;
  }

  _applyPerms() {
    PERMS.forEach((p) => this.classList.toggle(`np-${p}`, !this._can(p)));
    this.classList.toggle("np-notify", !this._can("admin") && !this._can("alerts"));
  }

  _renderUsers() {
    const box = this.$("usersSettings");
    if (!box || !this._can("admin")) return;
    const me = this._me ? this._me.id : "";
    const labels = { admin: "perm.admin", log: "perm.log", history: "perm.history", meds: "perm.meds", reminders: "perm.reminders", alerts: "perm.alerts" };
    box.innerHTML = (this._users || []).map((u) => {
      const admin = u.perms.includes("admin");
      const fixed = (p) => (admin && p !== "admin") || (u.ha_admin && p === "admin");
      const boxes = PERMS.map((p) => `
        <label class="check${fixed(p) ? " locked" : ""}"><input type="checkbox" data-uid="${esc(u.id)}" data-perm="${p}" ${admin || u.perms.includes(p) ? "checked" : ""} ${fixed(p) ? "disabled" : ""}>
          <span>${esc(this.t(labels[p]))}</span></label>`).join("");
      return `<div class="user-item">
        <div class="row-item">${this._av(u.name, "avatar", (this._profile(u.id) || {}).picture || "")}<span class="grow"><span class="med-name">${esc(u.name)}</span>${[u.id === me ? this.t("perm.you") : "", u.ha_admin ? this.t("perm.ha_admin") : ""].filter(Boolean).map((x) => `<span class="sub">${esc(x)}</span>`).join("")}</span></div>
        <div class="perm-grid">${boxes}</div></div>`;
    }).join("") || `<div class="empty">${esc(this.t("perm.no_users"))}</div>`;
  }

  async _onPermChange(e) {
    const cb = e.target.closest("input[data-perm]");
    if (!cb) return;
    const users = this._users || [];
    const map = {};
    users.forEach((u) => { if (!u.ha_admin) map[u.id] = u.perms.includes("admin") ? ["admin"] : u.perms.filter((p) => p !== "admin"); });
    const cur = new Set(map[cb.dataset.uid] || []);
    if (cb.checked) cur.add(cb.dataset.perm); else cur.delete(cb.dataset.perm);
    if (cb.dataset.perm === "admin" && !cb.checked) PERMS.filter((p) => p !== "admin").forEach((p) => cur.add(p));
    map[cb.dataset.uid] = cur.has("admin") ? ["admin"] : [...cur];
    if (!users.some((u) => u.ha_admin) && !Object.values(map).some((v) => v.includes("admin"))) {
      cb.checked = true;
      this._toast(this.t("errors.last_admin"));
      return;
    }
    try {
      this._apply(await this._api("PUT", "permissions", { permissions: map }));
      this._toast(this.t("toast.saved"));
    } catch (err) {
      this._renderUsers();
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  }

  _showSub(name) {
    if (name) this._sub = name;
    let sub = this._sub || "general";
    if (sub === "users" && !this._can("admin")) sub = this._sub = "general";
    this.$("setSeg").querySelectorAll("button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.sub === sub)));
    ["general", "meds", "people", "users"].forEach((n) => { this.$(`sub-${n}`).hidden = n !== sub; });
    if (this._subMenu === undefined) this._subMenu = true;
    this.$("tab-settings").classList.toggle("in-menu", this._subMenu);
    const titles = { general: "settings.general", meds: "settings.medications_title", people: "settings.people_title", users: "settings.users_title" };
    this.$("setTitle").textContent = this.t(titles[sub]);
  }

  _checkStorage(problems) {
    const banner = this.$("storageBanner");
    if (!banner) return;
    const list = Array.isArray(problems) ? problems : [];
    this._readOnly = list.length > 0;
    banner.hidden = !list.length;
    this.classList.toggle("read-only", this._readOnly);
    if (!list.length) { banner.innerHTML = ""; return; }
    const line = (p) => esc(this.t(p.kind === "lines" ? "storage.lines" : "storage.unreadable",
      { file: p.file, count: p.count, lines: (p.lines || []).join(", "), backup: p.backup || "" }));
    banner.innerHTML = `<strong>${esc(this.t("storage.intro"))}</strong>${list.map((p) => `<p>${line(p)}</p>`).join("")}<p>${esc(this.t("storage.fix"))}</p>`;
  }

  _checkVersion(server, files) {
    this._serverVersion = server || URL_VERSION || "";
    if (files !== undefined) this._filesVersion = files || "";
    const banner = this.$("updateBanner");
    if (!banner) return;
    const stale = !!this._serverVersion && !!this._filesVersion && this._serverVersion !== this._filesVersion;
    banner.hidden = !stale;
    if (stale) banner.textContent = this.t("update.restart", { page: this._filesVersion, server: this._serverVersion });
  }

  _profile(uid) { return (this._profiles || []).find((p) => p.id === uid); }

  _info(name) {
    const all = (this._settings && this._settings.person_info) || {};
    const key = Object.keys(all).find((k) => same(k, name));
    return key ? all[key] : null;
  }

  _picFor(name) {
    const info = this._info(name);
    if (!info) return "";
    if (info.avatar) return info.avatar;
    const profile = info.user_id && this._profile(info.user_id);
    return (profile && profile.picture) || "";
  }

  _av(name, cls = "avatar", pic) {
    const src = pic === undefined ? this._picFor(name) : pic;
    const bg = src ? `;background-image:url('${esc(String(src).replace(/['"\\\n()]/g, (c) => `%${c.charCodeAt(0).toString(16).padStart(2, "0")}`))}')` : "";
    return `<span class="${cls}${src ? " pic" : ""}" style="--c:${colorFor(name)}${bg}" aria-hidden="true">${src ? "" : esc(initials(name))}</span>`;
  }

  _canEditPerson(name) {
    if (this._can("admin")) return true;
    const info = this._info(name);
    return !!(info && this._me && info.user_id && info.user_id === this._me.id);
  }

  _renderPeople() {
    const count = this._people().length;
    this.$("subPeople").textContent = this.t(count === 1 ? "settings.sub_people_one" : "settings.sub_people", { n: count });
    const t = (k, v) => esc(this.t(k, v));
    const admin = this._can("admin");
    const people = this._people();
    const row = (p) => {
      const editable = this._canEditPerson(p);
      const open = editable && same(this._personOpen || "", p);
      const info = this._info(p) || {};
      const profile = info.user_id ? this._profile(info.user_id) : null;
      const head = `
        <div class="row-item med-head">${this._av(p)}
          <span class="grow"><span class="med-name">${esc(p)}</span>${profile ? `<span class="sub">${t("people.linked", { name: profile.name })}</span>` : ""}</span>
          ${editable ? `<button class="pill-btn" data-personopen="${esc(p)}" aria-expanded="${open}">${open ? X_SVG : EDIT_SVG}<span>${t(open ? "meds.close" : "meds.edit")}</span></button>` : ""}</div>`;
      if (!open) return `<div class="med-item">${head}</div>`;
      const options = (this._profiles || []).map((o) => `<option value="${esc(o.id)}" ${o.id === info.user_id ? "selected" : ""}>${esc(o.name)}</option>`).join("");
      return `<div class="med-item open">${head}
        <div class="person-edit">
          <div class="photo-row">${this._av(p, "avatar xl")}
            <div class="photo-actions">
              <button class="btn quiet" data-photo="${esc(p)}">${t("people.photo_change")}</button>
              ${info.avatar ? `<button class="pill-btn danger" data-photorm="${esc(p)}">${TRASH_SVG}<span>${t("people.photo_remove")}</span></button>` : ""}
            </div></div>
          <label class="name-field">${t("people.name")}
            <input class="field" data-pname="${esc(p)}" value="${esc(p)}" maxlength="60" autocomplete="off"></label>
          ${admin ? `<label class="name-field">${t("people.profile")}
            <select class="field" data-pprofile="${esc(p)}"><option value="">${t("people.profile_none")}</option>${options}</select></label>` : ""}
          ${admin ? `<div class="med-actions"><button class="pill-btn danger" data-rmperson="${esc(p)}">${TRASH_SVG}<span>${t("settings.remove")}</span></button></div>` : ""}
        </div></div>`;
    };
    this.$("peopleSettings").innerHTML = people.length ? people.map(row).join("") : `<div class="empty">${t("settings.people_empty")}</div>`;
  }

  _closeEditOutside(e) {
    if (!this._medOpen && !this._personOpen) return;
    const path = e.composedPath();
    if (path.some((n) => n instanceof Element && (n.classList.contains("scrim") || n.id === "photoFile"))) return;
    if (this._medOpen && !path.includes(this.$("medSettings"))) {
      this._medOpen = "";
      this._renderMeds();
    }
    if (this._personOpen && !path.includes(this.$("peopleSettings"))) {
      this._personOpen = "";
      this._renderPeople();
    }
  }

  _onPeopleClick(e) {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.personopen) {
      this._personOpen = same(this._personOpen || "", b.dataset.personopen) ? "" : b.dataset.personopen;
      this._renderPeople();
    } else if (b.dataset.photo) {
      this._photoFor = b.dataset.photo;
      const input = this.$("photoFile");
      input.value = "";
      input.click();
    } else if (b.dataset.photorm) {
      this._updatePerson(b.dataset.photorm, { avatar: "" });
    } else if (b.dataset.rmperson) {
      this._onRemoveName(e);
    }
  }

  async _onPeopleChange(e) {
    const name = e.target.closest("input[data-pname]");
    if (name) {
      const old = name.dataset.pname;
      const value = name.value.trim();
      if (!value || value === old) { name.value = old; return; }
      const target = same(old, value) ? "" : this._settings.people.find((p) => same(p, value));
      if (target && !this._can("admin")) {
        name.value = old;
        this._toast(this.t("toast.person_name_taken", { name: target }));
        return;
      }
      if (target && !(await this._confirm(this.t("confirm.merge_person", { old, name: target }), this.t("dialog.merge")))) {
        name.value = old;
        return;
      }
      this._updatePerson(old, { new_name: value, merge: !!target });
      return;
    }
    const profile = e.target.closest("select[data-pprofile]");
    if (profile) this._updatePerson(profile.dataset.pprofile, { user_id: profile.value });
  }

  async _updatePerson(name, patch) {
    try {
      const res = await this._api("POST", "people/update", { name, ...patch });
      if (patch.new_name !== undefined) {
        if (same(this._form.person || "", name)) this._form.person = res.name;
        if (same(this._filter || "", name)) this._filter = res.name;
        this._personOpen = res.name;
      }
      this._apply(res);
      this._renderSettings();
      this._toast(this.t(res.merged ? "toast.person_merged" : "toast.saved", { old: name, name: res.name }));
    } catch (err) {
      this._renderPeople();
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  }

  async _offerProfile(name) {
    if (!this._can("admin")) return;
    const info = this._info(name);
    if (info && info.user_id) return;
    const profile = (this._profiles || []).find((p) => same(p.name, name));
    if (!profile) return;
    const ok = await this._confirm(this.t("people.use_profile", { name: profile.name }), this.t("people.use_profile_ok"));
    if (ok) await this._updatePerson(this._settings.people.find((p) => same(p, name)) || name, { user_id: profile.id });
  }

  _onPhotoFile(e) {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = async () => {
      const data = await this._cropPhoto(img);
      URL.revokeObjectURL(url);
      if (data) this._updatePerson(this._photoFor, { avatar: data });
    };
    img.onerror = () => { URL.revokeObjectURL(url); this._toast(this.t("toast.photo_bad")); };
    img.src = url;
  }

  _cropPhoto(img) {
    return new Promise((resolve) => {
      const scrim = this.$("cropScrim");
      const canvas = this.$("cropCanvas");
      const zoom = this.$("cropZoom");
      const ctx = canvas.getContext("2d");
      const S = canvas.width;
      const R = S * 0.42;
      const base = (2 * R) / Math.min(img.width, img.height);
      const st = { z: 1, x: 0, y: 0 };
      const clamp = () => {
        const sc = base * st.z;
        const mx = Math.max(0, (img.width * sc) / 2 - R);
        const my = Math.max(0, (img.height * sc) / 2 - R);
        st.x = Math.min(mx, Math.max(-mx, st.x));
        st.y = Math.min(my, Math.max(-my, st.y));
      };
      const draw = () => {
        clamp();
        const sc = base * st.z;
        ctx.fillStyle = "#000";
        ctx.fillRect(0, 0, S, S);
        ctx.drawImage(img, S / 2 + st.x - (img.width * sc) / 2, S / 2 + st.y - (img.height * sc) / 2, img.width * sc, img.height * sc);
        ctx.save();
        ctx.fillStyle = "rgba(0,0,0,.55)";
        ctx.beginPath();
        ctx.rect(0, 0, S, S);
        ctx.arc(S / 2, S / 2, R, 0, Math.PI * 2, true);
        ctx.fill("evenodd");
        ctx.strokeStyle = "rgba(255,255,255,.9)";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(S / 2, S / 2, R, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      };
      const ratio = () => S / canvas.getBoundingClientRect().width;
      const pointers = new Map();
      let pinch = null;
      const down = (ev) => { canvas.setPointerCapture(ev.pointerId); pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY }); pinch = null; };
      const move = (ev) => {
        const prev = pointers.get(ev.pointerId);
        if (!prev) return;
        pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        if (pointers.size === 2) {
          const [a, b] = [...pointers.values()];
          const dist = Math.hypot(a.x - b.x, a.y - b.y);
          if (pinch) st.z = Math.min(4, Math.max(1, st.z * (dist / pinch)));
          pinch = dist;
          zoom.value = st.z;
        } else {
          st.x += (ev.clientX - prev.x) * ratio();
          st.y += (ev.clientY - prev.y) * ratio();
        }
        draw();
      };
      const up = (ev) => { pointers.delete(ev.pointerId); pinch = null; };
      const wheel = (ev) => { ev.preventDefault(); st.z = Math.min(4, Math.max(1, st.z * (ev.deltaY < 0 ? 1.08 : 1 / 1.08))); zoom.value = st.z; draw(); };
      const onZoom = () => { st.z = Number(zoom.value); draw(); };
      canvas.addEventListener("pointerdown", down);
      canvas.addEventListener("pointermove", move);
      canvas.addEventListener("pointerup", up);
      canvas.addEventListener("pointercancel", up);
      canvas.addEventListener("wheel", wheel, { passive: false });
      zoom.addEventListener("input", onZoom);
      zoom.value = 1;
      draw();
      scrim.hidden = false;
      this.$("cropOk").focus();
      const done = (ok) => {
        canvas.removeEventListener("pointerdown", down);
        canvas.removeEventListener("pointermove", move);
        canvas.removeEventListener("pointerup", up);
        canvas.removeEventListener("pointercancel", up);
        canvas.removeEventListener("wheel", wheel);
        zoom.removeEventListener("input", onZoom);
        this.$("cropOk").onclick = null; this.$("cropCancel").onclick = null; scrim.onkeydown = null;
        scrim.hidden = true;
        if (!ok) { resolve(""); return; }
        const out = document.createElement("canvas");
        out.width = out.height = 256;
        const o = out.getContext("2d");
        const sc = base * st.z * (256 / (2 * R));
        o.fillStyle = "#fff";
        o.fillRect(0, 0, 256, 256);
        o.drawImage(img, 128 + st.x * (256 / (2 * R)) - (img.width * sc) / 2, 128 + st.y * (256 / (2 * R)) - (img.height * sc) / 2, img.width * sc, img.height * sc);
        resolve(out.toDataURL("image/jpeg", 0.86));
      };
      this.$("cropOk").onclick = () => done(true);
      this.$("cropCancel").onclick = () => done(false);
      scrim.onkeydown = (ev) => { if (ev.key === "Escape") done(false); };
    });
  }

  _medSummary(m) {
    const parts = [];
    if (m.min_interval_h) parts.push(this.t("meds.min", { interval: this._fmtDuration(m.min_interval_h) }));
    if (m.max_per_day) parts.push(this.t("meds.max", { n: m.max_per_day }));
    return parts.length ? parts.join(" · ") : this.t("meds.no_limits");
  }

  _colorOwners(except) {
    return new Map((this._settings.medications || []).filter((m) => m.color && !same(m.name, except || "")).map((m) => [m.color, m.name]));
  }

  _unusedLong(name) {
    const last = this._sorted().find((e) => same(e.medication, name));
    return !last || Date.now() - parseTakenAt(last.taken_at) > 90 * 86400000;
  }

  _colorPicker(med, current) {
    const t = (k, v) => esc(this.t(k, v));
    const owners = this._colorOwners(med);
    const full = MED_COLORS.every((c) => owners.has(c) || c === current);
    const sw = MED_COLORS.map((c, i) => {
      const owner = owners.get(c);
      const locked = owner && !(full && this._unusedLong(owner));
      return `<button type="button" class="sw${owner ? " used" : ""}" style="--sw:${c}" role="radio" aria-checked="${c === current}" data-color="${c}"
        ${locked ? 'aria-disabled="true"' : ""} ${owner ? `data-tip="${t("settings.color_used", { name: owner })}"` : ""} aria-label="${t("settings.color_n", { n: i + 1 })}${owner ? ` · ${t("settings.color_used", { name: owner })}` : ""}"></button>`;
    }).join("");
    const hint = full ? t("settings.color_full") : !med ? t("settings.color_auto") : "";
    return `<div class="color-field" data-colormed="${esc(med)}">
      <span class="pos-label" id="colorLbl-${esc(med) || "new"}">${t("settings.color")}</span>
      <div class="swatches" role="radiogroup" aria-labelledby="colorLbl-${esc(med) || "new"}">${sw}</div>
      ${!med ? `<div class="color-preview">${current ? `<span class="mk" style="--mk:${current}"></span>` : ""}<span class="name">${esc(this.$("addMedName")?.value.trim() || this.t("settings.new_medication"))}</span><span class="lbl">${t("settings.color_preview")}</span></div>` : ""}
      ${hint ? `<p class="hint">${hint}</p>` : ""}
    </div>`;
  }

  async _onColorClick(e) {
    const b = e.target.closest(".sw[data-color]");
    if (!b) return false;
    const box = b.closest(".color-field");
    const med = box.dataset.colormed;
    const color = b.dataset.color;
    const owner = this._colorOwners(med).get(color);
    if (b.getAttribute("aria-disabled") === "true") { this._toast(this.t("settings.color_used", { name: owner })); return true; }
    if (!med) {
      this._newColor = this._newColor === color ? "" : color;
      box.outerHTML = this._colorPicker("", this._newColor);
      return true;
    }
    const next = this._clone();
    const m = next.medications.find((x) => x.name === med);
    if (!m || m.color === color) return true;
    m.color = color;
    if (owner) next.medications.find((x) => x.name === owner).color = "";
    await this._saveSettings(next, "toast.saved");
    return true;
  }

  _posologyEditor(rows, med) {
    const t = (k, v) => esc(this.t(k, v));
    const people = this._people();
    const units = UNITS.map((u) => [u, this._unit(u)]).sort((a, b) => a[1].localeCompare(b[1], this._locale));
    const line = (p, i) => {
      const used = rows.filter((x, j) => j !== i && x.person).map((x) => x.person.toLowerCase());
      return `<div class="pos-row" data-pos="${i}">
        <select class="field" data-pos-k="person" aria-label="${t("settings.posology_person")}">
          <option value="" ${p.person ? "" : "selected"} disabled>${t("form.choose")}</option>
          ${people.filter((n) => !used.includes(n.toLowerCase())).map((n) => `<option value="${esc(n)}" ${same(n, p.person || "") ? "selected" : ""}>${esc(n)}</option>`).join("")}
        </select>
        <input class="field num" data-pos-k="amount" inputmode="decimal" autocomplete="off" value="${esc(String(p.amount || "").replace(".", this._decimal()))}" aria-label="${t("form.dose_amount")}">
        <select class="field" data-pos-k="unit" aria-label="${t("form.dose_unit")}">${units.map(([u]) => `<option value="${u}" ${u === (p.unit || "mg") ? "selected" : ""}>${esc(this._unit(u, p.amount))}</option>`).join("")}</select>
        <button type="button" class="icon-btn" data-pos-rm="${i}" aria-label="${t("settings.remove")}">${X_SVG}</button>
      </div>`;
    };
    return `<div class="posology" data-posmed="${esc(med)}">
      <span class="pos-label">${t("settings.posology")}</span>
      ${rows.map(line).join("")}
      ${rows.length < people.length ? `<button type="button" class="link pos-add" data-pos-add>${PLUS_SVG}<span>${t("settings.add_posology")}</span></button>` : ""}
    </div>`;
  }

  _decimal() { return (1.5).toLocaleString(this._locale).charAt(1); }

  _readPosology(box) {
    return [...box.querySelectorAll(".pos-row")].map((row) => ({
      person: row.querySelector('[data-pos-k="person"]').value || "",
      amount: String(row.querySelector('[data-pos-k="amount"]').value || "").trim().replace(",", "."),
      unit: row.querySelector('[data-pos-k="unit"]').value,
    }));
  }

  _validPosology(rows) {
    return rows.filter((p) => p.person && Number(p.amount) > 0 && Number(p.amount) <= 100000);
  }

  _renderMeds() {
    const addColor = this.$("addMedColor");
    if (addColor) addColor.innerHTML = this._colorPicker("", this._newColor || "");
    const addPos = this.$("addMedPosology");
    if (addPos && !addPos.querySelector(".pos-row")) addPos.innerHTML = this._posologyEditor([], "");
    const count = (this._settings.medications || []).length;
    this.$("subMeds").textContent = this.t(count === 1 ? "settings.sub_meds_one" : "settings.sub_meds", { n: count });
    const t = (k, v) => esc(this.t(k, v));
    const all = [...this._settings.medications].sort((a, b) => byName(a.name, b.name));
    const search = this.$("medSearch");
    search.hidden = all.length < 7;
    const fold = (x) => String(x || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    const q = search.hidden ? "" : fold(search.value.trim());
    const meds = q ? all.filter((m) => fold(m.name).includes(q)) : all;
    const row = (m) => {
      const open = same(this._medOpen || "", m.name);
      const head = `
        <div class="row-item med-head">
          ${m.color ? `<span class="mk lg" style="--mk:${m.color}" aria-hidden="true"></span>` : ""}<span class="grow"><span class="med-name">${esc(m.name)}</span><span class="sub">${esc(this._medSummary(m))}</span></span>
          <button class="pill-btn need-meds" data-medopen="${esc(m.name)}" aria-expanded="${open}">${open ? X_SVG : EDIT_SVG}<span>${t(open ? "meds.close" : "meds.edit")}</span></button></div>`;
      if (!open) return `<div class="med-item">${head}</div>`;
      return `<div class="med-item open">${head}
        <label class="name-field">${t("people.name")}
          <input class="field" data-medname="${esc(m.name)}" value="${esc(m.name)}" maxlength="60" autocomplete="off"></label>
        <div class="med-limits">
          <label>${t("settings.min_interval")}
            <input class="field" type="number" min="0" max="168" step="0.5" inputmode="decimal" data-med="${esc(m.name)}" data-k="min_interval_h" value="${m.min_interval_h || ""}" placeholder="${t("settings.no_limit")}"></label>
          <label>${t("settings.max_per_day")}
            <input class="field" type="number" min="0" max="50" step="1" inputmode="numeric" data-med="${esc(m.name)}" data-k="max_per_day" value="${m.max_per_day || ""}" placeholder="${t("settings.no_limit")}"></label>
        </div>
        ${this._colorPicker(m.name, m.color)}
        <div class="med-extra">
          <label class="notes-field">${t("settings.med_notes")}
            <textarea class="field" rows="2" maxlength="300" data-mednotes="${esc(m.name)}">${esc(m.notes || "")}</textarea></label>
          ${this._posologyEditor(m.posology || [], m.name)}
        </div>
        <div class="med-actions">
          <button class="pill-btn danger" data-rmmed="${esc(m.name)}">${TRASH_SVG}<span>${t("settings.remove")}</span></button>
        </div></div>`;
    };
    this.$("medSettings").innerHTML = !all.length ? `<div class="empty">${t("settings.medications_empty")}</div>`
      : meds.length ? meds.map(row).join("") : `<div class="empty">${t("meds.no_match")}</div>`;
  }

  async _onTimingChange(e) {
    const input = e.target.closest("input[data-timing]");
    if (!input) return;
    const key = input.dataset.timing;
    const v = parseFloat(String(input.value).replace(",", "."));
    const next = this._clone();
    next.timing = { ...this._timing() };
    if (!Number.isFinite(v)) { input.value = String(next.timing[key]); return; }
    const clamped = Math.min(Math.max(v, parseFloat(input.min)), parseFloat(input.max));
    next.timing[key] = key === "interval_tolerance_min" || key === "day_tolerance_d" ? Math.round(clamped) : Math.round(clamped * 4) / 4;
    input.value = String(next.timing[key]);
    input.blur();
    await this._saveSettings(next, "toast.saved");
  }

  _onPosologyClick(e) {
    const add = e.target.closest("[data-pos-add]");
    const rm = e.target.closest("[data-pos-rm]");
    if (!add && !rm) return;
    const box = e.target.closest(".posology");
    const med = box.dataset.posmed;
    const rows = this._readPosology(box);
    if (add) rows.push({ person: "", amount: "", unit: rows.length ? rows[rows.length - 1].unit : "mg" });
    if (rm) rows.splice(+rm.dataset.posRm, 1);
    box.outerHTML = this._posologyEditor(rows, med);
    if (add) this.shadowRoot.querySelector(`.posology[data-posmed="${CSS.escape(med)}"] .pos-row:last-of-type select`)?.focus();
    if (rm && med) this._savePosology(med, rows);
  }

  _onPosologyChange(e) {
    const field = e.target.closest("[data-pos-k]");
    if (!field) return;
    const box = field.closest(".posology");
    const med = box.dataset.posmed;
    const rows = this._readPosology(box);
    if (field.dataset.posK !== "unit") box.outerHTML = this._posologyEditor(rows, med);
    const row = rows[+field.closest(".pos-row").dataset.pos];
    if (field.dataset.posK === "amount" && row.amount && !(Number(row.amount) > 0 && Number(row.amount) <= 100000)) { this._toast(this.t("toast.bad_dose")); return; }
    if (med && this._validPosology([row]).length) this._savePosology(med, rows);
  }

  async _savePosology(med, rows) {
    const next = this._clone();
    const m = next.medications.find((x) => x.name === med);
    if (!m) return;
    const keep = this._validPosology(rows);
    if (JSON.stringify(keep) === JSON.stringify(m.posology || [])) return;
    m.posology = keep;
    await this._saveSettings(next, "toast.saved");
  }

  async _onMedSettingChange(e) {
    const notes = e.target.closest("textarea[data-mednotes]");
    if (notes) {
      const next = this._clone();
      const m = next.medications.find((x) => x.name === notes.dataset.mednotes);
      if (!m || (m.notes || "") === notes.value.trim()) return;
      m.notes = notes.value.trim();
      await this._saveSettings(next, "toast.saved");
      return;
    }
    if (e.target.closest("[data-pos-k]")) return;
    const nameInput = e.target.closest("input[data-medname]");
    if (nameInput) { this._renameMedication(nameInput.dataset.medname, nameInput.value); return; }
    const input = e.target.closest("input[data-med]");
    if (!input) return;
    const next = this._clone();
    const m = next.medications.find((x) => x.name === input.dataset.med);
    if (!m) return;
    const v = parseFloat(String(input.value).replace(",", "."));
    m[input.dataset.k] = Number.isFinite(v) && v > 0 ? v : 0;
    input.blur();
    await this._saveSettings(next, "toast.saved");
  }

  async _addSettingName(kind) {
    const input = this.$(kind === "medication" ? "addMedName" : "addPersonName");
    const name = input.value.trim();
    if (!name) return;
    const next = this._clone();
    if (kind === "medication") {
      if (next.medications.some((m) => same(m.name, name))) { this._toast(this.t("toast.exists")); return; }
      const num = (id, max) => {
        const n = parseFloat(String(this.$(id).value).replace(",", "."));
        return n > 0 && n <= max ? n : 0;
      };
      next.medications.push({ name, min_interval_h: num("addMedMin", 168), max_per_day: Math.round(num("addMedMax", 50)),
        notes: this.$("addMedNotes").value.trim(), posology: this._validPosology(this._readPosology(this.$("addMedPosology"))), color: this._newColor || "" });
      const reused = this._newColor && next.medications.find((x) => x.color === this._newColor && x.name !== name);
      if (reused) reused.color = "";
      this._newColor = "";
      this.$("addMedMin").value = "";
      this.$("addMedMax").value = "";
      this.$("addMedNotes").value = "";
      this.$("addMedPosology").innerHTML = this._posologyEditor([], "");
    } else {
      if (next.people.some((p) => same(p, name))) { this._toast(this.t("toast.exists")); return; }
      next.people.push(name);
    }
    input.value = "";
    if (this.shadowRoot.activeElement) this.shadowRoot.activeElement.blur();
    try {
      this._apply(await this._api("PUT", "settings", next));
      this._renderSettings();
      this._toast(this.t("toast.added", { name }));
      if (kind !== "medication") await this._offerProfile(name);
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  }

  async _renameMedication(oldName, value) {
    const name = String(value || "").trim();
    if (!name || name === oldName) { this._renderMeds(); return; }
    const others = [...this._settings.medications.map((m) => m.name), ...this._data.entries.map((x) => x.medication)];
    const target = same(oldName, name) ? "" : others.find((m) => same(m, name));
    if (target) {
      const ok = await this._confirm(this.t("confirm.merge_medication", { old: oldName, name: target }), this.t("dialog.merge"));
      if (!ok) { this._renderMeds(); return; }
    }
    try {
      const res = await this._api("POST", "medications/rename", { from: oldName, to: name, merge: !!target });
      this._medOpen = res.name;
      if (same(this._form.medication || "", oldName)) this._form.medication = res.name;
      if (same(this._hf.med || "", oldName)) this._hf.med = res.name;
      this._apply(res);
      this._renderSettings();
      this._toast(this.t(res.merged ? "toast.medication_merged" : "toast.saved", { old: oldName, name: res.name }));
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  }

  async _onRemoveName(e) {
    const b = e.target.closest("button[data-rmmed], button[data-rmperson]");
    if (!b) return;
    const name = b.dataset.rmmed || b.dataset.rmperson;
    const ok = await this._confirm(this.t("confirm.remove_name", { name }), this.t("dialog.remove"), true);
    if (!ok) return;
    const next = this._clone();
    if (b.dataset.rmmed) next.medications = next.medications.filter((m) => m.name !== name);
    else next.people = next.people.filter((p) => p !== name);
    await this._saveSettings(next, "toast.removed");
  }
}

const LAYOUTS = ["auto", "classic", "a", "b", "c", "d"];
const DAY_END = "23:59";
const FORM_IDLE_MS = 5 * 60 * 1000;
const ACCENTS = ["theme", "green", "yellow", "red", "blue"];
const WIDE = 1000;

const LAYOUT_STYLE = `
  :host(.lay-a) { --paper:#F2F4F7; --surface:#FFFFFF; --sunk:#E9EDF2; --ink:#16202C; --muted:#56616F; --line:#DCE2E9; --primary:#0E6E6D; --primary-ink:#FFFFFF; --primary-soft:#E3F2F1; --focus:#2F6DA8; }
  :host(.lay-a.dark) { --paper:#0F151C; --surface:#17202A; --sunk:#1F2A36; --ink:#E7ECF2; --muted:#9AA6B4; --line:#283442; --primary:#3FC1B0; --primary-ink:#062A26; --primary-soft:#15302E; }
  :host(.lay-b) { --paper:#FFFFFF; --surface:#FFFFFF; --sunk:#F3F2F7; --ink:#1D1B26; --muted:#5F5C72; --line:#E6E4EE; --primary:#3B3486; --primary-ink:#FFFFFF; --primary-soft:#ECEAF8; --radius-lg:24px; }
  :host(.lay-b.dark) { --paper:#14131A; --surface:#1C1B24; --sunk:#26242F; --ink:#ECEAF4; --muted:#A7A3B8; --line:#2F2D3A; --primary:#A99FF5; --primary-ink:#17132E; --primary-soft:#2A2645; }
  :host(.lay-c), :host(.lay-c.dark) { --paper:#0F1714; --surface:#141F1A; --sunk:#1B2A23; --ink:#E8F1EC; --muted:#9DB1A7; --line:#2A3A33; --primary:#5FD3A1; --primary-ink:#062A1B; --primary-soft:#15241D; --amber:#E8A84E; --amber-soft:#382A16; --danger:#F2867D; --focus:#8AB8E8; --radius-lg:24px; }
  :host(.lay-d) { --paper:#F7F7F5; --surface:#FFFFFF; --sunk:#EFEFEC; --ink:#111827; --muted:#4B5563; --line:#E5E7EB; --primary:#2B59C3; --primary-ink:#FFFFFF; --primary-soft:#EEF2FC; --radius-lg:18px; }
  :host(.lay-d.dark) { --paper:#0E1117; --surface:#161B24; --sunk:#1E2430; --ink:#E6E9EF; --muted:#9AA3B2; --line:#2A3140; --primary:#7EA2F2; --primary-ink:#0B1630; --primary-soft:#1C2742; }
  :host(.accent.accent-green) { --primary:#1F7A5C; --primary-ink:#FFFFFF; --primary-soft:#E2F1EA; }
  :host(.accent.accent-yellow) { --primary:#A36B00; --primary-ink:#FFFFFF; --primary-soft:#FBF1DC; }
  :host(.accent.accent-red) { --primary:#B83227; --primary-ink:#FFFFFF; --primary-soft:#FBE7E4; }
  :host(.accent.accent-blue) { --primary:#2B59C3; --primary-ink:#FFFFFF; --primary-soft:#EEF2FC; }
  :host(.accent.accent-green.dark), :host(.accent.accent-green.lay-c) { --primary:#5FD3A1; --primary-ink:#062A1B; --primary-soft:#15302A; }
  :host(.accent.accent-yellow.dark), :host(.accent.accent-yellow.lay-c) { --primary:#F2C14E; --primary-ink:#2A1E00; --primary-soft:#3A2E12; }
  :host(.accent.accent-red.dark), :host(.accent.accent-red.lay-c) { --primary:#F2867D; --primary-ink:#330B07; --primary-soft:#3A1C1A; }
  :host(.accent.accent-blue.dark), :host(.accent.accent-blue.lay-c) { --primary:#7EA2F2; --primary-ink:#0B1630; --primary-soft:#1C2742; }
  .sub-title { font-size: 15px; font-weight: 600; margin: 18px 0 8px; }
  #accentSeg button { display: inline-flex; align-items: center; gap: 8px; }
  .swatch { width: 16px; height: 16px; border-radius: 50%; flex: none; box-shadow: inset 0 0 0 1px rgba(0,0,0,.12); }
  .sw-theme { background: conic-gradient(#23705D 0 25%, #C9930E 0 50%, #B83227 0 75%, #2B59C3 0); }
  .sw-green { background: #1F7A5C; }
  .sw-yellow { background: #E0A812; }
  .sw-red { background: #C8382C; }
  .sw-blue { background: #2B59C3; }

  nav button[hidden] { display: none; }
  @media (max-width: 759px) {
    :host(.lay-new) nav { position: fixed; left: 12px; right: 12px; bottom: calc(12px + env(safe-area-inset-bottom)); z-index: 6; max-width: none; margin: 0; padding: 6px; gap: 4px; background: var(--surface); border: 1px solid var(--line); border-radius: 20px; box-shadow: 0 6px 24px rgba(15, 23, 42, .14); }
    :host(.lay-new) nav button { flex: 1 1 0; min-width: 0; padding: 11px 1px; border: 0; border-radius: 14px; font-weight: 600; color: var(--muted); font-size: clamp(10.5px, 3.05vw, 14px); letter-spacing: -0.01em; transition: background-color .15s, color .15s; }
    @media (max-width: 420px) {
      :host(.lay-new) nav { left: 8px; right: 8px; bottom: calc(8px + env(safe-area-inset-bottom)); padding: 4px; gap: 2px; border-radius: 18px; }
      :host(.lay-new) nav button { padding: 11px 0; font-size: clamp(10px, 2.95vw, 14px); letter-spacing: -0.02em; }
    }
    :host(.lay-new) nav button[aria-selected="true"] { background: var(--primary); color: var(--primary-ink, #fff); }
    :host(.lay-new) main { padding-bottom: calc(110px + env(safe-area-inset-bottom)); }
    :host(.lay-new) .toast { bottom: calc(86px + env(safe-area-inset-bottom)); }
  }

  .sheet-scrim { position: fixed; inset: 0; z-index: 9; background: rgba(8, 12, 16, .5); display: flex; align-items: flex-end; justify-content: center; }
  .sheet-scrim[hidden] { display: none; }
  .sheet { width: 100%; max-width: 640px; max-height: 92vh; max-height: 92dvh; overflow-y: auto; overscroll-behavior: contain; background: var(--surface); border-radius: 24px 24px 0 0; padding: 0 16px calc(16px + env(safe-area-inset-bottom)); }
  @media (min-width: 760px) { .sheet-scrim { align-items: center; padding: 24px; } .sheet { border-radius: 24px; max-height: 88vh; } }
  .sheet-head { position: sticky; top: 0; z-index: 2; background: var(--surface); display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 0 10px; }
  .sheet-head h2 { margin: 0; font-size: 20px; }
  .sheet #formPanel, .inline-form #formPanel { border: 0; padding: 0; background: none; }
  .sheet .ticket-dock { position: sticky; bottom: calc(-16px - env(safe-area-inset-bottom)); z-index: 2; margin: 0 -16px calc(-16px - env(safe-area-inset-bottom)); padding: 12px 16px calc(12px + env(safe-area-inset-bottom)); background: var(--surface); border-radius: 0; }
  .sheet .ticket-dock .ticket { margin: 0; }
  .inline-form .ticket-dock { position: static; margin: 0; padding: 0; background: none; }
  .round-btn { width: 44px; height: 44px; border-radius: 50%; border: 0; background: var(--sunk); color: var(--ink); display: grid; place-items: center; cursor: pointer; font-size: 22px; line-height: 1; flex: none; }

  .h-title { margin: 0; font-size: clamp(28px, 7vw, 36px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.1; }
  .h-sub { margin: 0; font-size: 14px; font-weight: 600; color: var(--muted); }
  .cta { width: 100%; min-height: 56px; border: 0; border-radius: 18px; background: var(--primary); color: var(--primary-ink); font-size: 17px; font-weight: 700; cursor: pointer; }
  .next-card { background: var(--ink); color: var(--paper); border-radius: 22px; padding: 18px; display: grid; gap: 12px; }
  .next-card .row { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
  .next-card .lbl { margin: 0; font-size: 14px; font-weight: 600; opacity: .75; }
  .next-card .big { margin: 0; font-size: 32px; font-weight: 800; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
  .next-card .what { display: flex; align-items: center; gap: 12px; min-width: 0; }
  .next-card .what p { margin: 0; }
  .next-card .what .m { font-size: 18px; font-weight: 700; overflow-wrap: anywhere; }
  .next-card .what .s { font-size: 14px; opacity: .75; }
  .next-card .btns { display: flex; gap: 10px; flex-wrap: wrap; }
  .next-card .btns button { flex: 1 1 130px; min-height: 46px; border-radius: 14px; font-weight: 700; font-size: 15px; cursor: pointer; }
  .next-card .go { border: 0; background: var(--primary); color: var(--primary-ink); }
  .next-card .skip { border: 1px solid currentColor; background: transparent; color: inherit; opacity: .9; }
  .next-card.none { background: var(--sunk); color: var(--muted); font-weight: 600; }
  .next-card .nc-item { display: grid; gap: 12px; }
  .next-card .nc-item + .nc-item { border-top: 1px solid color-mix(in srgb, currentColor 18%, transparent); padding-top: 12px; }
  .upcoming .late-text { color: var(--amber); font-weight: 600; }
  .late-tag { display: inline-block; margin: 4px 0 2px; padding: 2px 9px; border-radius: 999px; background: var(--amber-soft); color: var(--amber); font-size: 12px; font-weight: 600; vertical-align: 2px; }
  :host(:not(.dark):not(.lay-c)) .next-card .late-tag { background: #3A2E12; color: #F2C14E; }
  .next-card .nc-more { justify-self: start; background: none; border: 0; padding: 4px 0; color: inherit; opacity: .85; font: inherit; font-weight: 600; text-decoration: underline; cursor: pointer; }
  .next-card .nc-after { margin: 0; padding-top: 10px; border-top: 1px solid color-mix(in srgb, currentColor 18%, transparent); font-size: 14px; opacity: .75; }
  .avatar.lg { width: 44px; height: 44px; font-size: 16px; }

  .ha { display: grid; gap: 18px; align-items: start; }
  .ha-head { display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; flex-wrap: wrap; }
  .ha-line { list-style: none; margin: 0; padding: 0; }
  .ha-line li { display: grid; grid-template-columns: 52px 22px minmax(0, 1fr) auto; align-items: start; column-gap: 6px; }
  .ha-line .t { font-size: 15px; font-weight: 700; padding-top: 1px; font-variant-numeric: tabular-nums; }
  .ha-line .rail { display: flex; flex-direction: column; align-items: center; align-self: stretch; }
  .ha-line .dot { width: 12px; height: 12px; border-radius: 50%; background: var(--primary); margin-top: 5px; flex: none; box-sizing: border-box; }
  .ha-line .dot.miss { background: none; border: 2px solid var(--amber); }
  .ha-line .dot.plan { background: none; border: 2px dashed var(--primary); }
  .ha-line .dot.late { background: var(--amber-soft); border: 2px solid var(--amber); }
  .ha-line .dot.missed { background: none; border: 2px solid var(--muted); }
  .ha-line li.late .s { color: var(--amber); font-weight: 600; }
  .ha-line li.missed .m, .ha-line li.missed .t { color: var(--muted); }
  .ha-line .rl { flex: 1; width: 2px; background: var(--line); min-height: 18px; }
  .ha-line li:last-child .rl { display: none; }
  .ha-line .body { padding-bottom: 16px; min-width: 0; }
  .ha-line .m { margin: 0; font-size: 16px; font-weight: 650; overflow-wrap: anywhere; }
  .ha-line .s { margin: 2px 0 0; font-size: 14px; color: var(--muted); overflow-wrap: anywhere; }
  .ha-line .miss .m, .ha-line li.miss .m { text-decoration: line-through; color: var(--muted); }
  .ha-line li.miss .s { color: var(--amber); font-weight: 600; }
  .ha-line li.plan .m, .ha-line li.plan .t { color: var(--primary); }
  .ha-line .edit { margin: 0 0 8px 8px; }
  .ha-cta { position: sticky; bottom: calc(80px + env(safe-area-inset-bottom)); z-index: 3; }
  .ha-cta .cta { box-shadow: 0 8px 20px rgba(0,0,0,.18); }
  @media (min-width: 760px) { .ha-cta { bottom: 16px; } }
  @media (min-width: ${WIDE}px) {
    .ha { grid-template-columns: minmax(0, 1fr) minmax(360px, 440px); gap: 28px; }
    .ha-cta { display: none; }
    .inline-form { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 20px; }
  }
  @media (max-width: ${WIDE - 1}px) { .inline-form { display: none; } }

  .hb { display: grid; gap: 18px; }
  .hb-banner { display: flex; align-items: center; gap: 12px; border-radius: 20px; padding: 14px 16px; background: var(--amber-soft); color: var(--ink); border: 0; text-align: left; cursor: pointer; width: 100%; }
  .hb-banner strong { display: block; font-size: 16px; }
  .hb-banner span { font-size: 14px; color: var(--muted); }
  .hb-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
  .hb-card { --c: var(--primary); text-align: left; border: 0; cursor: pointer; border-radius: 24px; padding: 16px; min-height: 170px; display: flex; flex-direction: column; gap: 10px; color: var(--ink);
    background: color-mix(in srgb, var(--c) 14%, var(--surface)); }
  .hb-card .av { width: 50px; height: 50px; border-radius: 17px; background: var(--c); color: #fff; display: grid; place-items: center; font-size: 21px; font-weight: 800; }
  .hb-card .n { margin-top: auto; font-size: 20px; font-weight: 800; overflow-wrap: anywhere; }
  .hb-card .l { font-size: 14px; color: var(--muted); font-weight: 600; overflow-wrap: anywhere; }
  .hb-card .nx { font-size: 13px; font-weight: 700; color: var(--ink); }
  .hb-card .nx.late { color: var(--amber); }
  .hb-card .pg { height: 7px; border-radius: 4px; background: var(--surface); overflow: hidden; }
  .hb-card .pg i { display: block; height: 100%; background: var(--c); border-radius: 4px; }
  .hb-head { --c: var(--primary); display: flex; align-items: center; gap: 14px; border-radius: 26px; padding: 16px; background: color-mix(in srgb, var(--c) 14%, var(--surface)); }
  .hb-head .av { width: 60px; height: 60px; border-radius: 20px; background: var(--c); color: #fff; display: grid; place-items: center; font-size: 26px; font-weight: 800; flex: none; }
  .hb-meds { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
  .hb-med { border: 1px solid var(--line); border-radius: 22px; padding: 16px; display: grid; gap: 12px; background: var(--surface); }
  .hb-med.due { border: 2px solid var(--primary); }
  .hb-med.late { border-color: var(--amber); }
  .hb-med .m { margin: 0; font-size: 18px; font-weight: 800; overflow-wrap: anywhere; }
  .hb-med .s { margin: 2px 0 0; font-size: 14px; color: var(--muted); }
  .hb-med .acts { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
  .hb-med .acts .btn { flex: 1 1 140px; min-height: 48px; font-size: 16px; }
  .hb-other { min-height: 52px; border: 2px dashed var(--line); border-radius: 22px; background: none; color: var(--muted); font-weight: 700; font-size: 15px; cursor: pointer; width: 100%; }
  @media (min-width: ${WIDE}px) { .hb-grid { grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); } }

  .hc { max-width: 560px; margin: 0 auto; display: grid; gap: 20px; }
  .hc-steps { display: flex; gap: 6px; }
  .hc-steps i { width: 30px; height: 6px; border-radius: 3px; background: var(--line); }
  .hc-steps i.on { background: var(--primary); }
  .hc-q { margin: 0; font-size: clamp(34px, 10vw, 46px); font-weight: 800; line-height: 1.05; letter-spacing: -0.02em; }
  .hc-list { display: grid; gap: 12px; }
  .hc-opt { min-height: 80px; border: 1px solid var(--line); border-radius: 24px; background: var(--surface); color: var(--ink); display: flex; align-items: center; gap: 16px; padding: 12px 18px; text-align: left; cursor: pointer; width: 100%; }
  .hc-opt:hover, .hc-opt:focus-visible { border-color: var(--primary); }
  .hc-opt .avatar { width: 50px; height: 50px; font-size: 20px; }
  .hc-opt .n { display: block; font-size: 23px; font-weight: 700; overflow-wrap: anywhere; }
  .hc-opt .s { font-size: 15px; color: var(--muted); }
  .hc-sentence { margin: 0; font-size: clamp(26px, 7.5vw, 34px); font-weight: 700; line-height: 1.45; }
  .hc-sentence b { background: var(--sunk); border-radius: 12px; padding: 0 10px; color: var(--primary); white-space: nowrap; }
  .hc-info { display: flex; gap: 12px; align-items: flex-start; background: var(--sunk); border-radius: 18px; padding: 14px 16px; font-size: 15px; }
  .hc-info.warn { background: var(--amber-soft); color: var(--amber); }
  .hc-go { min-height: 68px; border-radius: 34px; border: 0; background: var(--primary); color: var(--primary-ink); font-size: 20px; font-weight: 800; cursor: pointer; width: 100%; }
  .hc-links { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .hc-done { text-align: center; display: grid; gap: 16px; justify-items: center; padding-top: 24px; }
  .hc-done .ok { width: 96px; height: 96px; border-radius: 50%; background: var(--primary); color: var(--primary-ink); display: grid; place-items: center; font-size: 48px; font-weight: 800; }

  .hd { display: grid; gap: 20px; align-items: start; }
  .hd-head { display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; flex-wrap: wrap; }
  .hd-nav { display: flex; gap: 8px; }
  .hd-nav button { min-width: 44px; height: 44px; border-radius: 12px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-weight: 600; cursor: pointer; padding: 0 14px; }
  .hd-wrap { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-lg); overflow-x: auto; }
  .hd-grid { --dot: 16px; --dgap: 6px; display: grid; grid-template-columns: minmax(150px, 200px) repeat(7, minmax(48px, 1fr)); min-width: 560px; }
  @media (max-width: 599px) { .hd-grid { --dot: 10px; --dgap: 3px; grid-template-columns: 128px repeat(7, minmax(46px, 1fr)); min-width: 450px; } .hd-row { padding-left: 10px; gap: 8px; } .hd-row .avatar { display: none; } }
  .hd-h b { display: block; font-size: 15px; color: var(--ink); }
  .hd-h.today b { color: var(--primary); }
  .hd-grid > * { border-bottom: 1px solid var(--line); }
  .hd-grid .hd-h { border-left: 1px solid var(--line); padding: 12px 4px; font-size: 13px; font-weight: 650; color: var(--muted); text-align: center; background: var(--sunk); }
  .hd-grid .hd-h.first { border-left: 0; text-align: left; padding-left: 14px; position: sticky; left: 0; z-index: 2; }
  .hd-grid .hd-h.today { color: var(--primary); }
  .hd-row { padding: 12px 10px 12px 14px; display: flex; gap: 10px; align-items: center; position: sticky; left: 0; background: var(--surface); z-index: 1; min-width: 0; }
  .hd-row .w { min-width: 0; }
  .hd-row strong { display: block; font-size: 15px; font-weight: 650; overflow-wrap: anywhere; }
  .hd-row span.p { font-size: 13px; color: var(--muted); }
  .hd-cell { border-left: 1px solid var(--line); padding: 24px max(0px, calc((100% - 3 * var(--dot) - 2 * var(--dgap) - 1.5px) / 2)) 10px; display: grid; grid-template-columns: repeat(auto-fit, var(--dot)); grid-auto-rows: var(--dot); gap: var(--dgap); align-content: start; justify-content: center; min-height: 64px; }
  .hd-cell.today { background: color-mix(in srgb, var(--primary) 7%, var(--surface)); }
  .hd-dot { width: var(--dot, 20px); height: var(--dot, 20px); box-sizing: border-box; border-radius: 50%; border: 0; padding: 0; cursor: pointer; background: var(--c, var(--primary)); }
  .hd-dot.miss { background: none; border: 2px solid var(--amber); }
  .hd-dot.plan { background: none; border: 2px dashed var(--c, var(--muted)); cursor: default; }
  .hd-dot.late { background: var(--amber-soft); border: 2px solid var(--amber); cursor: default; }
  .hd-legend { display: flex; gap: 16px; flex-wrap: wrap; font-size: 13px; color: var(--muted); align-items: center; }
  .hd-legend span { display: inline-flex; gap: 6px; align-items: center; }
  .hd-legend i { width: 12px; height: 12px; border-radius: 50%; background: var(--primary); display: inline-block; box-sizing: border-box; }
  .hd-legend i.miss { background: none; border: 2px solid var(--amber); }
  .hd-legend i.plan { background: none; border: 2px dashed var(--muted); }
  .hd-legend i.late { background: var(--amber-soft); border: 2px solid var(--amber); }
  .hd-side { display: grid; gap: 18px; }
  @media (min-width: ${WIDE}px) {
    .hd { grid-template-columns: minmax(0, 1fr) minmax(330px, 400px); }
    .hd-side .cta { display: none; }
  }
`;

const LayoutMixin = {
  _layoutChoice() { const v = this._lsGet("dosary.layout"); return LAYOUTS.includes(v) ? v : "auto"; },
  _accentChoice() { const v = this._lsGet("dosary.accent"); return ACCENTS.includes(v) ? v : "theme"; },
  _layout() {
    const c = this._layoutChoice();
    if (c !== "auto") return c;
    return window.innerWidth >= WIDE ? "d" : "a";
  },
  _isNew() { return this._layout() !== "classic"; },
  _wide() { return window.innerWidth >= WIDE; },

  _applyLayout() {
    if (!this._built) return;
    const lay = this._layout();
    this._lay = lay;
    ["classic", "a", "b", "c", "d"].forEach((l) => this.classList.toggle(`lay-${l}`, l === lay));
    this.classList.toggle("lay-new", lay !== "classic");
    const accent = this._accentChoice();
    this.classList.toggle("accent", accent !== "theme");
    ACCENTS.forEach((a) => this.classList.toggle(`accent-${a}`, a === accent && a !== "theme"));
    const home = this.shadowRoot.querySelector('nav button[data-tab="home"]');
    const log = this.shadowRoot.querySelector('nav button[data-tab="log"]');
    home.hidden = lay === "classic";
    log.hidden = lay !== "classic";
    if (lay !== "classic") home.textContent = this.t(`layout.home_${lay}`);
    if (lay === "classic" && this._tabName === "home") this._tabName = "log";
    if (lay !== "classic" && this._tabName === "log") this._tabName = "home";
    const form = this.$("formPanel");
    if (form && this.$("home").contains(form)) this._formHome.insertBefore(form, this._formHome.firstChild);
    this.$("home").innerHTML = this._homeSkeleton(lay);
    this._closeSheet(true);
    this._placeForm();
    this._tab(this._tabName, true);
    this._renderHome();
    this._renderLayoutSeg();
  },

  _homeSkeleton(lay) {
    if (lay === "a") return `<div class="ha"><div id="homeMain"></div><aside class="inline-form" id="inlineForm"></aside></div>`;
    if (lay === "d") return `<div class="hd"><div id="homeMain"></div><aside class="hd-side"><div id="homeNext"></div><button class="cta" data-open="1">${esc(this.t("layout.log_dose"))}</button><div class="inline-form" id="inlineForm"></div></aside></div>`;
    return `<div id="homeMain"></div>`;
  },

  _placeForm() {
    const form = this.$("formPanel");
    if (!form) return;
    if (this._sheetOpen) { if (form.parentNode !== this.$("sheetBody")) this.$("sheetBody").appendChild(form); return; }
    const slot = this.$("inlineForm");
    if (slot && this._wide() && this._isNew()) { if (form.parentNode !== slot) slot.appendChild(form); return; }
    if (form.parentNode !== this._formHome) this._formHome.insertBefore(form, this._formHome.firstChild);
  },

  _formInline() { const s = this.$("inlineForm"); return !!(s && this._isNew() && this._wide()); },

  _openSheet() {
    if (this._formInline() && this._tabName === "home") {
      this._placeForm();
      this.$("formPanel").scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    this._sheetOpen = true;
    this.$("sheetTitle").textContent = this.t(this._form.editing ? (this._form.status === "skipped" ? "form.editing_skipped" : "form.editing") : "layout.log_dose");
    this.$("sheet").hidden = false;
    this._placeForm();
    this.$("sheetBody").scrollTop = 0;
    this.$("sheetClose").focus();
  },

  _closeSheet(silent) {
    if (!this._sheetOpen) return;
    this._sheetOpen = false;
    this.$("sheet").hidden = true;
    if (!silent && this._form.editing) this._stopEdit();
    this._placeForm();
  },

  _openForm(person, medication) {
    this._resetForm();
    if (person) this._form.person = person;
    this._form.medication = medication || "";
    if (person && !this._people().some((p) => same(p, person))) this._form.person = person;
    this._suggestDose();
    this._renderLog();
    this._openSheet();
    this._armFormIdle();
  },

  _suggestFor(person, medication) {
    const pos = this._posologyFor(person, medication);
    if (pos) return { amount: pos.amount, unit: pos.unit, posology: true };
    const withDose = this._sorted().filter((e) => e.dose_amount && same(e.medication, medication));
    const pick = withDose.find((e) => same(e.person, person)) || withDose[0];
    return pick ? { amount: pick.dose_amount, unit: pick.dose_unit || "mg" } : { amount: "", unit: "" };
  },

  _lastFor(person, medication) {
    return this._sorted().find((e) => same(e.person, person) && (!medication || same(e.medication, medication)) && e.status !== "skipped");
  },

  async _quickLog(person, medication, opts = {}) {
    const d = new Date();
    const dose = opts.amount !== undefined ? opts : this._suggestFor(person, medication);
    const warning = this._doseWarning(person, medication, d);
    if (warning && !(await this._confirm(`${warning}\n\n${this.t("warn.continue")}`, this.t("dialog.log_anyway")))) return null;
    const before = new Set(this._data.entries.map((e) => e.id));
    try {
      const data = await this._api("POST", "entries", {
        person, medication, taken_at: toTakenAt(d), dose_amount: dose.amount || "", dose_unit: dose.amount ? dose.unit : "",
        notes: (opts.notes || "").trim(), status: "taken",
      });
      const added = data.entries.find((e) => !before.has(e.id));
      this._apply(data);
      const r = this._settings.reminders.find((x) => x.mode === "interval" && x.enabled && same(x.person, person) && same(x.medication, medication));
      const due = r && this._nextDue(r);
      const msg = due
        ? this.t("layout.given_next", { medication, person, time: toTimeStr(d), next: toTimeStr(due) })
        : this.t("toast.logged", { medication, person, time: toTimeStr(d) });
      if (added) this._toast(msg, { label: this.t("layout.undo"), run: () => this._undo(added.id) });
      else this._toast(msg);
      return added || {};
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
      return null;
    }
  },

  async _undo(id) {
    try {
      this._apply(await this._api("DELETE", `entries/${encodeURIComponent(id)}`));
      this._toast(this.t("layout.undone"));
    } catch (err) {
      this._toast(this.t("toast.not_deleted", { error: this._errMsg(err) }));
    }
  },

  async _skipNext(rid, at) {
    try {
      const res = await this._api("POST", `reminders/${encodeURIComponent(rid)}/skip`, { at });
      this._apply(res);
      this._toast(this.t("toast.reminder_skipped", { time: at.slice(11), devices: res.devices.join(", "), account: res.account }));
    } catch (err) {
      this._toast(this.t("toast.not_saved", { error: this._errMsg(err) }));
    }
  },

  _dueSoon(hours = 24) {
    const limit = Date.now() + hours * 3600000;
    return this._settings.reminders
      .filter((r) => !(r.mode === "interval" && this._lateDue(r)))
      .map((r) => ({ r, due: this._nextDue(r) }))
      .filter((x) => x.due && x.due.getTime() <= limit)
      .sort((a, b) => a.due - b.due || byName(a.r.person, b.r.person));
  },

  _cardItem(x) {
    const { r, due, late } = x;
    const dose = this._suggestFor(r.person, r.medication);
    const doseTxt = dose.amount ? ` ${this._doseText(dose.amount, dose.unit)}` : "";
    const sub = r.mode === "interval" ? this.t("reminders.every", { interval: this._fmtDuration(r.interval_h) }) : this._timesText(r);
    const tag = late ? `<span class="late-tag">${esc(this.t("layout.late_for", { when: this._fmtDuration((Date.now() - due) / 3600000) }))}</span>` : "";
    return `<div class="nc-item${late ? " late" : ""}">
      <div class="what">${this._av(r.person, "avatar lg")}
        <div><p class="m">${this._mk(r.medication)}${esc(r.medication + doseTxt)}</p>${tag}<p class="s">${esc(r.person)} · ${esc(sub)}</p>${this._medInfo(r.medication)?.notes ? `<p class="s card-note">${esc(this._medInfo(r.medication).notes)}</p>` : ""}</div></div>
      <div class="btns">
        <button class="go" data-open="1" data-open-p="${esc(r.person)}" data-open-m="${esc(r.medication)}">${esc(this.t("layout.give_now"))}</button>
        <button class="skip" data-skip-r="${esc(r.id)}" data-skip-at="${toTakenAt(due)}">${esc(this.t("layout.skip_this"))}</button>
      </div></div>`;
  },

  _nextCard() {
    const late = this._late();
    const soon = this._dueSoon(24);
    if (!late.length && !soon.length) return `<div class="next-card none">${esc(this.t("today.no_upcoming"))}</div>`;
    const group = late.length ? late : soon.filter((x) => toTakenAt(x.due) === toTakenAt(soon[0].due));
    const limit = this._ncAll ? group.length : 3;
    const label = late.length
      ? this.t("layout.due_now")
      : this.t(group.length > 1 ? "layout.next_many_in" : "layout.next_in", { when: this._ago(group[0].due) });
    const after = late.length && soon.length ? soon[0] : null;
    const more = group.length - limit;
    return `<section class="next-card${late.length ? " has-late" : ""}" aria-label="${esc(this.t("today.upcoming"))}">
      <div class="row"><p class="lbl">${esc(label)}</p><p class="big">${toTimeStr(group[0].due)}</p></div>
      ${group.slice(0, limit).map((x) => this._cardItem(x)).join("")}
      ${more > 0 ? `<button class="nc-more" data-ncall="1">${esc(this.t("layout.see_more", { n: more }))}</button>` : ""}
      ${after ? `<p class="nc-after">${esc(this.t("layout.after", { time: toTimeStr(after.due), medication: after.r.medication, person: after.r.person }))}${soon.filter((x) => toTakenAt(x.due) === toTakenAt(after.due)).length > 1 ? ` ${esc(this.t("layout.and_more", { n: soon.filter((x) => toTakenAt(x.due) === toTakenAt(after.due)).length - 1 }))}` : ""}</p>` : ""}
    </section>`;
  },

  _renderHome() {
    if (!this._built || !this._isNew() || !this.$("homeMain")) return;
    const lay = this._lay;
    if (lay === "a") this._renderA();
    else if (lay === "b") this._renderB();
    else if (lay === "c") this._renderC();
    else if (lay === "d") this._renderD();
    this._placeForm();
  },

  _todayItems() {
    const today = toDateStr(new Date());
    const items = this._sorted().filter((e) => e.taken_at.startsWith(today)).map((e) => ({ at: parseTakenAt(e.taken_at), e }));
    for (const { r, due } of this._dueSoon(24)) if (toDateStr(due) === today) items.push({ at: due, r });
    for (const { r, due } of this._late()) items.push({ at: due, r, late: true });
    for (const x of this._missedToday()) items.push(x);
    return items.sort((a, b) => b.at - a.at);
  },

  _renderA() {
    const items = this._todayItems();
    const done = items.filter((x) => x.e).length, todo = items.filter((x) => x.r && !x.missed).length;
    const now = new Date();
    const date = now.toLocaleDateString(this._locale, { weekday: "long", day: "numeric", month: "long" });
    const li = items.map((x) => {
      if (x.r) {
        const kind = x.late ? "late" : x.missed ? "missed" : "plan";
        const status = x.late
          ? this.t("layout.late_until", { time: toTimeStr(new Date(x.at.getTime() + this._windowH(x.r) * 3600000)) })
          : this.t(x.missed ? "layout.not_logged" : "layout.planned");
        return `<li class="${kind}"><span class="t">${toTimeStr(x.at)}</span><span class="rail"><span class="dot ${kind}"></span><span class="rl"></span></span>
          <div class="body"><p class="m">${esc(x.r.medication)} · ${esc(x.r.person)}</p><p class="s">${esc(status)}</p></div><span></span></li>`;
      }
      const e = x.e, skipped = e.status === "skipped";
      const dose = !skipped && e.dose_amount ? ` ${this._doseText(e.dose_amount, e.dose_unit)}` : "";
      const sub = skipped ? this.t("history.skipped") + (e.notes ? ` · ${e.notes}` : "") : [e.notes, e.logged_by && !same(e.logged_by, e.person) ? this.t("history.logged_by", { name: e.logged_by }) : ""].filter(Boolean).join(" · ");
      return `<li class="${skipped ? "miss" : ""}"><span class="t">${toTimeStr(x.at)}</span><span class="rail"><span class="dot${skipped ? " miss" : ""}"></span><span class="rl"></span></span>
        <div class="body"><p class="m">${esc(e.medication + dose)} · ${esc(e.person)}</p>${sub ? `<p class="s">${esc(sub)}</p>` : ""}</div>
        ${this._canEdit(e) ? `<button class="ibtn edit" data-edit="${esc(e.id)}" aria-label="${esc(this.t("history.edit"))}" data-tip="${esc(this.t("history.edit"))}">${EDIT_SVG}</button>` : "<span></span>"}</li>`;
    }).join("");
    this.$("homeMain").innerHTML = `
      <div style="display:grid;gap:18px">
        <div class="ha-head"><div><p class="h-sub">${esc(date.charAt(0).toUpperCase() + date.slice(1))}</p><h1 class="h-title">${esc(this.t("today.title"))}</h1></div>
          <p class="h-sub">${esc(this.t("layout.summary", { done, todo }))}</p></div>
        ${this._nextCard()}
        <h2 style="margin:4px 0 0">${esc(this.t("layout.day"))}</h2>
        ${items.length ? `<ol class="ha-line">${li}</ol>` : `<p class="empty">${esc(this.t("today.empty"))}</p>`}
        <div class="ha-cta"><button class="cta" data-open="1">${esc(this.t("layout.log_dose"))}</button></div>
      </div>`;
  },

  _renderB() {
    const person = this._bPerson && this._people().find((p) => same(p, this._bPerson));
    if (person) return this._renderBPerson(person);
    this._bPerson = "";
    const lateAll = this._late();
    const next = lateAll[0] || this._dueSoon(24)[0];
    const banner = next ? `<button class="hb-banner${next.late ? " late" : ""}" data-bperson="${esc(next.r.person)}"><span style="flex:1"><strong>${esc(this.t("layout.b_next", { person: next.r.person, time: toTimeStr(next.due) }))}</strong><span>${esc(next.r.medication)} · ${esc(next.late ? this.t("layout.late_for", { when: this._fmtDuration((Date.now() - next.due) / 3600000) }) : this._ago(next.due))}</span></span><span aria-hidden="true">›</span></button>` : "";
    const cards = this._people().map((p) => {
      const last = this._lastFor(p);
      const mineLate = lateAll.find((x) => same(x.r.person, p));
      const mine = mineLate || this._dueSoon(48).find((x) => same(x.r.person, p));
      let progress = "";
      if (mine && mine.r.mode === "interval") {
        const lastM = this._lastFor(p, mine.r.medication);
        if (lastM) {
          const span = mine.due - parseTakenAt(lastM.taken_at);
          const pct = Math.max(4, Math.min(100, Math.round(100 * (Date.now() - parseTakenAt(lastM.taken_at)) / span)));
          progress = `<span class="pg"><i style="width:${pct}%"></i></span>`;
        }
      }
      return `<button class="hb-card" style="--c:${colorFor(p)}" data-bperson="${esc(p)}">
        ${this._av(p, "av")}
        <span class="n">${esc(p)}</span>
        <span class="l">${last ? esc(`${last.medication} · ${this._ago(parseTakenAt(last.taken_at))}`) : esc(this.t("layout.nothing_yet"))}</span>
        ${progress}${mine ? `<span class="nx${mine.late ? " late" : ""}">${esc(this.t(mine.late ? "layout.late_since" : "layout.next_at", { time: toTimeStr(mine.due) }))}</span>` : ""}
      </button>`;
    }).join("");
    const hour = new Date().getHours();
    const hello = this.t(hour < 12 ? "layout.hello_morning" : hour < 20 ? "layout.hello_afternoon" : "layout.hello_evening");
    this.$("homeMain").innerHTML = `<div class="hb">
      <div><p class="h-sub">${esc(hello)}</p><h1 class="h-title">${esc(this.t("layout.b_title"))}</h1></div>
      ${banner}
      ${cards ? `<div class="hb-grid">${cards}</div>` : `<p class="empty">${esc(this.t("settings.people_empty"))}</p>`}
      <button class="hb-other" data-open="1">${esc(this.t("layout.log_other"))}</button>
    </div>`;
  },

  _renderBPerson(p) {
    const today = toDateStr(new Date());
    const recent = this._sorted().filter((e) => same(e.person, p));
    const meds = [];
    const add = (m) => { if (m && !meds.some((x) => same(x, m))) meds.push(m); };
    this._late().filter((x) => same(x.r.person, p)).forEach((x) => add(x.r.medication));
    this._dueSoon(72).filter((x) => same(x.r.person, p)).forEach((x) => add(x.r.medication));
    this._settings.reminders.filter((r) => r.enabled && same(r.person, p)).forEach((r) => add(r.medication));
    recent.filter((e) => Date.now() - parseTakenAt(e.taken_at) < 30 * 86400000).forEach((e) => add(e.medication));
    const tiles = meds.slice(0, 8).map((m, i) => {
      const dose = this._suggestFor(p, m);
      const last = this._lastFor(p, m);
      const late = this._late().find((x) => same(x.r.person, p) && same(x.r.medication, m));
      const due = late || this._dueSoon(72).find((x) => same(x.r.person, p) && same(x.r.medication, m));
      const sub = [last ? this._ago(parseTakenAt(last.taken_at)) : this.t("layout.never"), due ? this.t(due.late ? "layout.late_since" : "layout.next_at", { time: toTimeStr(due.due) }) : ""].filter(Boolean).join(" · ");
      return `<div class="hb-med${(i === 0 && due) || late ? " due" : ""}${late ? " late" : ""}">
        <div><p class="m">${esc(m)}${dose.amount ? ` ${esc(this._doseText(dose.amount, dose.unit))}` : ""}</p><p class="s">${esc(sub)}</p></div>
        <div class="acts"><button class="btn" data-quick-p="${esc(p)}" data-quick-m="${esc(m)}">${esc(this.t("layout.give_now"))}</button>
        <button class="link" data-open="1" data-open-p="${esc(p)}" data-open-m="${esc(m)}">${esc(this.t("layout.other_dose"))}</button></div>
      </div>`;
    }).join("");
    const todayList = recent.filter((e) => e.taken_at.startsWith(today));
    this.$("homeMain").innerHTML = `<div class="hb">
      <div><button class="link" data-bback="1">‹ ${esc(this.t("layout.back"))}</button></div>
      <div class="hb-head" style="--c:${colorFor(p)}">${this._av(p, "av")}
        <div><h1 class="h-title" style="font-size:30px">${esc(p)}</h1><p class="h-sub">${esc(this.t("layout.doses_today", { n: todayList.length }))}</p></div></div>
      <h2 style="margin:0">${esc(this.t("layout.give_med"))}</h2>
      ${tiles ? `<div class="hb-meds">${tiles}</div>` : ""}
      <button class="hb-other" data-open="1" data-open-p="${esc(p)}">${esc(this.t("layout.other_med"))}</button>
      <div class="panel"><h2>${esc(this.t("today.title"))}</h2><div class="compact">${todayList.length ? todayList.map((e) => this._doseRow(e, true)).join("") : `<div class="empty">${esc(this.t("today.empty"))}</div>`}</div></div>
    </div>`;
  },

  _renderC() {
    const c = this._c || (this._c = { step: 1 });
    const steps = (n) => `<div class="hc-steps" aria-label="${esc(this.t("layout.step", { n, total: 3 }))}">${[1, 2, 3].map((i) => `<i class="${i <= n ? "on" : ""}"></i>`).join("")}</div>`;
    const top = (n) => `<div style="display:flex;justify-content:space-between;align-items:center">${n > 1 ? `<button class="link" data-cback="1">‹ ${esc(this.t("layout.back"))}</button>` : `<span></span>`}${steps(n)}</div>`;
    let html = "";
    if (c.step === 4) {
      html = `<div class="hc-done"><h1 class="hc-q" style="font-size:36px">${esc(this.t("layout.c_done"))}</h1>
        <p class="h-sub" style="font-size:16px">${esc(c.doneText || "")}</p>
        ${c.undoId ? `<button class="btn quiet" data-cundo="1">${esc(this.t("layout.undo"))}</button>` : ""}
        <button class="hc-go" data-cagain="1">${esc(this.t("layout.c_again"))}</button></div>`;
    } else if (c.step === 1) {
      const opts = this._people().map((p) => {
        const last = this._lastFor(p);
        const due = this._late().find((x) => same(x.r.person, p)) || this._dueSoon(24).find((x) => same(x.r.person, p));
        const sub = [last ? `${last.medication} · ${this._ago(parseTakenAt(last.taken_at))}` : this.t("layout.nothing_yet"), due ? this.t(due.late ? "layout.late_since" : "layout.next_at", { time: toTimeStr(due.due) }) : ""].filter(Boolean).join(" · ");
        return `<button class="hc-opt" data-cperson="${esc(p)}">${this._av(p)}<span><span class="n">${esc(p)}</span><span class="s">${esc(sub)}</span></span></button>`;
      }).join("");
      html = `${top(1)}<div><p class="h-sub">${esc(this.t("layout.step", { n: 1, total: 3 }))}</p><h1 class="hc-q">${esc(this.t("layout.c_who"))}</h1></div>
        <div class="hc-list">${opts}</div>
        <div class="hc-links"><button class="link" data-open="1">${esc(this.t("form.other_person"))}</button><button class="link" data-tab="history">${esc(this.t("nav.history"))}</button></div>`;
    } else if (c.step === 2) {
      const meds = this._medNames();
      const opts = meds.map((m) => {
        const last = this._lastFor(c.person, m);
        const dose = this._suggestFor(c.person, m);
        const sub = [dose.amount ? this._doseText(dose.amount, dose.unit) : "", last ? this._ago(parseTakenAt(last.taken_at)) : ""].filter(Boolean).join(" · ");
        return `<button class="hc-opt" data-cmed="${esc(m)}"><span><span class="n">${esc(m)}</span>${sub ? `<span class="s">${esc(sub)}</span>` : ""}</span></button>`;
      }).join("");
      html = `${top(2)}<div><p class="h-sub">${esc(c.person)}</p><h1 class="hc-q">${esc(this.t("layout.c_what"))}</h1></div>
        <div class="hc-list">${opts}</div>
        <div class="hc-links"><button class="link" data-open="1" data-open-p="${esc(c.person)}">${esc(this.t("form.other_medication"))}</button></div>`;
    } else {
      const dose = this._suggestFor(c.person, c.med);
      const now = new Date();
      const warn = this._doseWarning(c.person, c.med, now);
      const last = this._lastFor(c.person, c.med);
      const r = this._settings.reminders.find((x) => x.mode === "interval" && x.enabled && same(x.person, c.person) && same(x.medication, c.med));
      const nextAfter = r ? this._nextAfterDose(r, now) : null;
      const info = warn
        ? `<div class="hc-info warn" role="status">${esc(warn)}</div>`
        : `<div class="hc-info">${esc(last ? this.t("layout.c_last", { when: this._ago(parseTakenAt(last.taken_at)) }) : this.t("layout.c_first"))}</div>`;
      html = `${top(3)}<div><p class="h-sub">${esc(this.t("layout.c_confirm"))}</p>
        <p class="hc-sentence"><b>${esc(c.person)}</b> ${esc(this.t("layout.c_takes"))} <b>${esc(c.med)}</b>${dose.amount ? ` <b>${esc(this._doseText(dose.amount, dose.unit))}</b>` : ""} <b>${esc(this.t("layout.now"))}</b></p></div>
        ${info}
        <label class="form-grid" style="gap:8px"><span style="font-size:15px;color:var(--muted)">${esc(this.t("form.notes"))}</span><input class="field" id="cNote" maxlength="200" placeholder="${esc(this.t("form.notes_placeholder"))}" autocomplete="off" value="${esc(c.note || "")}"></label>
        ${r && nextAfter ? `<p class="h-sub" style="font-size:15px">${esc(this.t("layout.c_reminder", { interval: this._fmtDuration(r.interval_h), time: toTimeStr(nextAfter) }))}</p>` : ""}
        <button class="hc-go" data-cconfirm="1">${esc(this.t("layout.c_go"))}</button>
        <div class="hc-links"><button class="link" data-open="1" data-open-p="${esc(c.person)}" data-open-m="${esc(c.med)}">${esc(this.t("layout.c_change"))}</button></div>`;
    }
    const keep = this.shadowRoot.activeElement && this.shadowRoot.activeElement.id === "cNote";
    if (keep) return;
    this.$("homeMain").innerHTML = `<div class="hc">${html}</div>`;
  },

  async _cConfirm() {
    const c = this._c;
    const note = this.$("cNote") ? this.$("cNote").value : "";
    const added = await this._quickLog(c.person, c.med, { ...this._suggestFor(c.person, c.med), notes: note });
    if (!added) return;
    this._c = { step: 4, undoId: added.id, doneText: `${c.med} · ${c.person} · ${toTimeStr(new Date())}` };
    this._renderHome();
  },

  _weekStart(offset) {
    const d = new Date(); d.setHours(0, 0, 0, 0);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7) + 7 * offset);
    return d;
  },

  _planned(from, to) {
    const out = [];
    const now = new Date();
    for (const x of this._late()) if (x.due >= from && x.due < to) out.push({ r: x.r, at: x.due, late: true });
    for (const r of this._settings.reminders) {
      if (!r.enabled) continue;
      const until = r.ends_at ? parseTakenAt(r.ends_at) : null;
      if (r.mode === "interval") {
        let due = this._nextDue(r, true);
        let guard = 0;
        while (due && due < to && guard++ < 200) {
          if (until && due > until) break;
          if (due >= from && due > now) out.push({ r, at: due });
          due = new Date(due.getTime() + r.interval_h * 3600000);
        }
      } else {
        for (let d = new Date(from); d < to; d.setDate(d.getDate() + 1)) {
          if (!this._occursOn(r, d)) continue;
          for (const at of this._timesOn(r, d)) {
            if (at > now && (!r.until || toDateStr(at) <= r.until) && (!until || at <= until)) out.push({ r, at });
          }
        }
      }
    }
    return out;
  },

  _dotStyle(m) {
    const c = this._medColor(m);
    return c ? ` style="--c:${c}"` : "";
  },

  _renderD() {
    const off = this._dWeek || 0;
    const start = this._weekStart(off);
    const end = new Date(start); end.setDate(end.getDate() + 7);
    const days = [...Array(7)].map((_, i) => { const d = new Date(start); d.setDate(d.getDate() + i); return d; });
    const today = toDateStr(new Date());
    const entries = this._data.entries.filter((e) => { const d = parseTakenAt(e.taken_at); return d >= start && d < end; });
    const planned = this._planned(start, end);
    const keys = [];
    const key = (p, m) => { if (!keys.some((k) => same(k.p, p) && same(k.m, m))) keys.push({ p, m }); };
    entries.forEach((e) => key(e.person, e.medication));
    planned.forEach((x) => key(x.r.person, x.r.medication));
    keys.sort((a, b) => byName(a.p, b.p) || byName(a.m, b.m));
    const head = `<span class="hd-h first">${esc(this.t("layout.d_row"))}</span>` + days.map((d) => {
      const wd = d.toLocaleDateString(this._locale, { weekday: "short" }).replace(/[.,]/g, "").slice(0, 3);
      return `<span class="hd-h${toDateStr(d) === today ? " today" : ""}">${esc(wd.charAt(0).toUpperCase() + wd.slice(1))}<b>${d.getDate()}</b></span>`;
    }).join("");
    const rows = keys.map(({ p, m }) => {
      const r = this._settings.reminders.find((x) => x.enabled && same(x.person, p) && same(x.medication, m));
      const sub = r ? (r.mode === "interval" ? this.t("reminders.every", { interval: this._fmtDuration(r.interval_h) }) : this._timesText(r)) : "";
      const cells = days.map((d) => {
        const ds = toDateStr(d);
        const dots = entries.filter((e) => same(e.person, p) && same(e.medication, m) && e.taken_at.startsWith(ds)).sort((a, b) => a.taken_at.localeCompare(b.taken_at)).map((e) => {
          const label = `${e.taken_at.slice(11)} · ${e.status === "skipped" ? this.t("history.skipped") : this._doseText(e.dose_amount, e.dose_unit) || e.medication}${e.notes ? ` · ${e.notes}` : ""}`;
          return this._canEdit(e)
            ? `<button class="hd-dot${e.status === "skipped" ? " miss" : ""}"${this._dotStyle(m)} data-edit="${esc(e.id)}" data-tip="${esc(label)}" aria-label="${esc(`${m}, ${p}: ${label}`)}"></button>`
            : `<span class="hd-dot${e.status === "skipped" ? " miss" : ""}"${this._dotStyle(m)} data-tip="${esc(label)}" aria-label="${esc(`${m}, ${p}: ${label}`)}"></span>`;
        }).join("") + planned.filter((x) => same(x.r.person, p) && same(x.r.medication, m) && toDateStr(x.at) === ds).map((x) => `<span class="hd-dot ${x.late ? "late" : "plan"}"${this._dotStyle(m)} data-tip="${esc(`${toTimeStr(x.at)} · ${this.t(x.late ? "layout.late" : "layout.planned")}`)}" aria-label="${esc(`${m}, ${p}: ${toTimeStr(x.at)} · ${this.t(x.late ? "layout.late" : "layout.planned")}`)}"></span>`).join("");
        return `<div class="hd-cell${ds === today ? " today" : ""}">${dots}</div>`;
      }).join("");
      return `<div class="hd-row">${this._av(p)}<span class="w"><strong>${this._mk(m)}${esc(m)}</strong><span class="p">${esc(p)}${sub ? ` · ${esc(sub)}` : ""}</span></span></div>${cells}`;
    }).join("");
    const last = new Date(end); last.setDate(last.getDate() - 1);
    const range = `${start.toLocaleDateString(this._locale, { day: "numeric", month: "short" })} – ${last.toLocaleDateString(this._locale, { day: "numeric", month: "short" })}`;
    this.$("homeMain").innerHTML = `<div style="display:grid;gap:16px;min-width:0">
      <div class="hd-head"><div><h1 class="h-title">${esc(this.t(off === 0 ? "layout.d_this" : "layout.d_week"))}</h1><p class="h-sub">${esc(range)}</p></div>
        <div class="hd-nav"><button data-dweek="-1" aria-label="${esc(this.t("layout.d_prev"))}">‹</button><button data-dweek="0">${esc(this.t("time.today"))}</button><button data-dweek="1" aria-label="${esc(this.t("layout.d_next"))}">›</button></div></div>
      <div class="hd-wrap">${keys.length ? `<div class="hd-grid">${head}${rows}</div>` : `<p class="empty" style="padding:16px">${esc(this.t("layout.d_empty"))}</p>`}</div>
      <div class="hd-legend"><span><i></i>${esc(this.t("history.f_taken"))}</span><span><i class="miss"></i>${esc(this.t("history.f_skipped"))}</span><span><i class="plan"></i>${esc(this.t("layout.planned"))}</span>${this._late().length ? `<span><i class="late"></i>${esc(this.t("layout.late"))}</span>` : ""}<span>${esc(this.t("layout.d_hint"))}</span></div>
    </div>`;
    this.$("homeNext").innerHTML = this._nextCard();
    const wrap = this.shadowRoot.querySelector(".hd-wrap");
    const col = wrap && wrap.querySelector(".hd-h.today");
    if (wrap && col && wrap.scrollWidth > wrap.clientWidth) {
      const first = wrap.querySelector(".hd-h.first").offsetWidth;
      wrap.scrollLeft = Math.max(0, col.offsetLeft - first - col.offsetWidth);
    }
  },

  async _onHomeClick(e) {
    const b = e.target.closest("button");
    if (!b) return;
    const d = b.dataset;
    if (d.ncall) { this._ncAll = true; this._renderHome(); return; }
    if (d.quickP) { await this._quickLog(d.quickP, d.quickM); return; }
    if (d.skipR) { await this._skipNext(d.skipR, d.skipAt); return; }
    if (d.edit) { this._startEdit(d.edit); return; }
    if (d.del) { this._delete(d.del); return; }
    if (d.open) { this._openForm(d.openP || "", d.openM || ""); return; }
    if (d.tab) { this._tab(d.tab); return; }
    if (d.bperson) { this._bPerson = d.bperson; this._renderHome(); window.scrollTo(0, 0); return; }
    if (d.bback) { this._bPerson = ""; this._renderHome(); return; }
    if (d.cperson) { this._c = { step: 2, person: d.cperson }; this._renderHome(); window.scrollTo(0, 0); return; }
    if (d.cmed) { this._c = { ...this._c, step: 3, med: d.cmed, note: "" }; this._renderHome(); window.scrollTo(0, 0); return; }
    if (d.cback) { const c = this._c; this._c = c.step === 3 ? { step: 2, person: c.person } : { step: 1 }; this._renderHome(); return; }
    if (d.cconfirm) { await this._cConfirm(); return; }
    if (d.cundo) { const id = this._c.undoId; this._c = { step: 1 }; await this._undo(id); this._renderHome(); return; }
    if (d.cagain) { this._c = { step: 1 }; this._renderHome(); return; }
    if (d.dweek !== undefined) { this._dWeek = d.dweek === "0" ? 0 : (this._dWeek || 0) + Number(d.dweek); this._renderHome(); }
  },

  _renderLayoutSeg() {
    const seg = this.$("layoutSeg");
    if (!seg) return;
    const cur = this._layoutChoice();
    seg.innerHTML = LAYOUTS.map((l) => `<button data-layout="${l}" aria-pressed="${l === cur}">${esc(this.t(`layout.name_${l}`))}</button>`).join("");
    const accents = this.$("accentSeg");
    const chosen = this._accentChoice();
    if (accents) accents.innerHTML = ACCENTS.map((a) => `<button data-accent="${a}" aria-pressed="${a === chosen}"><span class="swatch sw-${a}" aria-hidden="true"></span><span>${esc(this.t(`layout.color_${a}`))}</span></button>`).join("");
  },

  _onAccentPick(e) {
    const b = e.target.closest("button[data-accent]");
    if (!b) return;
    this._lsSet("dosary.accent", b.dataset.accent);
    this._applyLayout();
    this._toast(this.t("layout.color_changed", { name: this.t(`layout.color_${b.dataset.accent}`) }));
  },

  _onLayoutPick(e) {
    const b = e.target.closest("button[data-layout]");
    if (!b) return;
    this._lsSet("dosary.layout", b.dataset.layout);
    this._applyLayout();
    this._toast(this.t("layout.changed", { name: this.t(`layout.name_${b.dataset.layout}`) }));
  },

  _onResize() {
    clearTimeout(this._resizeTimer);
    this._resizeTimer = setTimeout(() => {
      if (!this._built) return;
      if (this._layout() !== this._lay) this._applyLayout();
      else { this._placeForm(); }
    }, 150);
  },
};

Object.assign(DosaryPanel.prototype, LayoutMixin);

if (!customElements.get("dosary-panel")) {
  customElements.define("dosary-panel", DosaryPanel);
}
