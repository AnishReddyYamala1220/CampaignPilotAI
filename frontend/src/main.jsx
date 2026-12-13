import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Bell,
  BrainCircuit,
  BriefcaseBusiness,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  ClipboardList,
  Clock3,
  Command,
  Download,
  FileBarChart,
  FileCheck2,
  Filter,
  FlaskConical,
  FolderSearch,
  Gauge,
  Globe2,
  Image,
  Layers3,
  LayoutDashboard,
  LifeBuoy,
  LogOut,
  Menu,
  MessageSquareText,
  Moon,
  MoreHorizontal,
  Play,
  Plus,
  RefreshCw,
  Search,
  Send,
  Settings,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Users,
  Wallet,
  Workflow,
  X,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import "./style.css";
const API = import.meta.env.VITE_API_URL || "/api";
async function api(path, token, opts = {}) {
  const r = await fetch(API + path, {
    ...opts,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: "Bearer " + token } : {}),
      ...(opts.headers || {}),
    },
  });
  const d = await r
    .json()
    .catch(() => ({ detail: "Unexpected server response" }));
  if (!r.ok) throw new Error(d.detail || "Request failed");
  return d;
}
const nav = [
  {
    label: "Workspace",
    items: [
      ["Overview", LayoutDashboard],
      ["AI Copilot", MessageSquareText],
      ["Campaigns", BriefcaseBusiness],
      ["Decision Studio", BrainCircuit],
      ["Creative Lab", Image],
      ["Experiments", FlaskConical],
    ],
  },
  {
    label: "Intelligence",
    items: [
      ["Evidence Vault", FolderSearch],
      ["Analytics", BarChart3],
      ["Reports", FileBarChart],
    ],
  },
  {
    label: "Manage",
    items: [
      ["Profile & Access", Users],
      ["Settings", Settings],
    ],
  },
];
function Logo({ small = false }) {
  return (
    <div className="brand">
      <div className="brand-mark">
        <Sparkles size={small ? 17 : 20} />
      </div>
      {!small && (
        <div className="brand-name">
          CampaignPilot<span>AI</span>
          <small>MARKETING INTELLIGENCE</small>
        </div>
      )}
    </div>
  );
}
function Auth({ onAuth }) {
  const [mode, setMode] = useState("login"),
    [name, setName] = useState(""),
    [email, setEmail] = useState(""),
    [password, setPassword] = useState(""),
    [busy, setBusy] = useState(false),
    [err, setErr] = useState(""),
    [show, setShow] = useState(false);
  async function submit(e) {
    e.preventDefault();
    setErr("");
    setBusy(true);
    try {
      const d = await api(
        "/auth/" + (mode === "login" ? "login" : "signup"),
        null,
        { method: "POST", body: JSON.stringify({ name, email, password }) },
      );
      onAuth(d);
    } catch (x) {
      setErr(x.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="auth-shell">
      <div className="auth-left">
        <div className="auth-top">
          <Logo />
        </div>
        <div className="auth-copy">
          <div className="eyebrow">
            <span className="pulse" /> INTELLIGENCE THAT MOVES PERFORMANCE
          </div>
          <h1>
            Make every
            <br />
            <em>marketing dollar</em>
            <br />
            work harder.
          </h1>
          <p>
            One command center for campaign evidence, creative intelligence, and
            confident budget decisions.
          </p>
          <div className="auth-proof">
            <div className="proof-avatars">
              <b>MK</b>
              <b>JD</b>
              <b>AL</b>
              <b>+</b>
            </div>
            <div>
              <strong>Built for decisive teams</strong>
              <small>From fragmented signals to clear next steps.</small>
            </div>
          </div>
        </div>
        <div className="auth-bottom">
          <span>© 2026 CampaignPilot AI</span>
          <span>Privacy · Security · Support</span>
        </div>
        <div className="auth-orbit orbit-one" />
        <div className="auth-orbit orbit-two" />
      </div>
      <div className="auth-right">
        <div className="auth-mobile-logo">
          <Logo />
        </div>
        <div className="auth-card">
          <div className="auth-welcome">
            <div className="auth-icon">
              <ShieldCheck size={21} />
            </div>
            <div className="eyebrow">YOUR CAMPAIGN COMMAND CENTER</div>
            <h2>
              {mode === "login" ? "Welcome back" : "Create your workspace"}
            </h2>
            <p>
              {mode === "login"
                ? "Sign in to continue to your intelligence dashboard."
                : "Start turning campaign data into better decisions."}
            </p>
          </div>
          <form onSubmit={submit}>
            {mode === "signup" && (
              <label>
                Full name
                <div className="field">
                  <Users size={17} />
                  <input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Your name"
                    required
                  />
                </div>
              </label>
            )}
            <label>
              Work email
              <div className="field">
                <MessageSquareText size={17} />
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  required
                />
              </div>
            </label>
            <label>
              Password
              <div className="field">
                <ShieldCheck size={17} />
                <input
                  type={show ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="At least 8 characters"
                  minLength="8"
                  required
                />
                <button
                  type="button"
                  className="text-button"
                  onClick={() => setShow(!show)}
                >
                  {show ? "Hide" : "Show"}
                </button>
              </div>
            </label>
            {mode === "login" && (
              <div className="form-meta">
                <label className="remember">
                  <input type="checkbox" /> Remember me
                </label>
                <span className="muted">Secure local workspace</span>
              </div>
            )}
            {err && <div className="error-msg">{err}</div>}
            <button className="primary-btn auth-submit" disabled={busy}>
              {busy
                ? "Please wait…"
                : mode === "login"
                  ? "Sign in to workspace"
                  : "Create account"}
              <ArrowRight size={17} />
            </button>
          </form>
          <div className="auth-switch">
            {mode === "login"
              ? "New to CampaignPilot?"
              : "Already have an account?"}
            <button
              onClick={() => {
                setMode(mode === "login" ? "signup" : "login");
                setErr("");
              }}
            >
              {mode === "login" ? "Create an account" : "Sign in"}
            </button>
          </div>
          <div className="auth-secure">
            <ShieldCheck size={14} /> Passwords are securely hashed and stored
            locally.
          </div>
        </div>
        <div className="auth-foot">
          By continuing, you agree to our <u>Terms of Service</u> and{" "}
          <u>Privacy Policy</u>.
        </div>
      </div>
    </div>
  );
}
function App() {
  const [token, setToken] = useState(localStorage.getItem("cp_token") || "");
  const [user, setUser] = useState(null);
  const [page, setPage] = useState("Overview");
  const [dashboard, setDashboard] = useState(null);
  const [cases, setCases] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [query, setQuery] = useState("");
  const [campaignFilter, setCampaignFilter] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [err, setErr] = useState("");
  const [mobile, setMobile] = useState(false);
  const [briefs, setBriefs] = useState([]);
  const [runs, setRuns] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [media, setMedia] = useState([]);
  function accept(d) {
    localStorage.setItem("cp_token", d.token);
    setToken(d.token);
    setUser(d.user);
  }
  function logout() {
    localStorage.removeItem("cp_token");
    setToken("");
    setUser(null);
    setDashboard(null);
  }
  async function refresh() {
    try {
      const [d, c, r, a] = await Promise.all([
        api("/dashboard", token),
        api("/cases", token),
        api("/runs", token),
        api("/analytics", token),
      ]);
      setDashboard(d);
      setCases(c.cases);
      setRuns(r.runs);
      setAnalytics(a);
      setUser(d.user);
      setErr("");
    } catch (e) {
      if (e.message.includes("sign in") || e.message.includes("session"))
        logout();
      else setErr(e.message);
    }
  }
  useEffect(() => {
    if (token) refresh();
  }, [token]);
  useEffect(() => {
    if (token && ["Evidence Vault", "Reports", "Creative Lab"].includes(page))
      api("/briefs", token)
        .then((x) => setBriefs(x.briefs))
        .catch(() => {});
    if (token && page === "Creative Lab")
      api("/media", token)
        .then((x) => setMedia(x.assets))
        .catch(() => {});
  }, [token, page]);
  async function run(caseId = null) {
    setBusy(true);
    setErr("");
    setNotice("");
    try {
      const d = await api("/agent/run", token, {
        method: "POST",
        body: JSON.stringify(
          caseId ? { case_id: caseId } : { all_cases: true },
        ),
      });
      setNotice(d.message);
      await refresh();
      if (caseId) openCase(caseId);
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function openCase(id) {
    setSelected(id);
    try {
      setDetail(await api("/cases/" + id, token));
    } catch (e) {
      setErr(e.message);
    }
  }
  const filtered = useMemo(
    () =>
      cases.filter(
        (c) =>
          (!query ||
            (c.case_id + " " + c.campaign_id + " " + c.question)
              .toLowerCase()
              .includes(query.toLowerCase())) &&
          (!campaignFilter || c.campaign_id === campaignFilter),
      ),
    [cases, query, campaignFilter],
  );
  if (!token) return <Auth onAuth={accept} />;
  if (!user)
    return (
      <div className="loading-screen">
        <Logo />
        <span>Loading your workspace…</span>
      </div>
    );
  const stats = dashboard?.stats || {};
  const campaigns = dashboard?.campaigns || [];
  return (
    <div className="app-shell">
      <aside className={"sidebar " + (mobile ? "mobile-open" : "")}>
        <div className="side-brand">
          <Logo />
        </div>
        <div className="workspace-switch">
          <div className="workspace-avatar">CP</div>
          <div>
            <b>Campaign workspace</b>
            <small>Personal environment</small>
          </div>
          <ChevronDown size={15} />
        </div>
        <nav>
          {nav.map((group) => (
            <div className="nav-group" key={group.label}>
              <div className="nav-label">{group.label}</div>
              {group.items.map(([label, Icon]) => (
                <button
                  key={label}
                  className={"nav-item " + (page === label ? "active" : "")}
                  onClick={() => {
                    setPage(label);
                    setMobile(false);
                    setSelected(null);
                  }}
                >
                  <Icon size={17} />
                  <span>{label}</span>
                  {label === "Decision Studio" && (
                    <span className="nav-new">AI</span>
                  )}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="plan-card">
            <div className="plan-top">
              <Sparkles size={15} />
              <span>AI WORKSPACE</span>
            </div>
            <b>Evidence-led decisions.</b>
            <p>Ground every recommendation in the data you trust.</p>
            <div className="plan-line">
              <span />
              <span />
            </div>
          </div>
          <button className="nav-item" onClick={() => setPage("Settings")}>
            <LifeBuoy size={17} />
            Help & support
          </button>
          <div className="user-mini">
            <div className="user-avatar">
              {(user.name || "U").slice(0, 1).toUpperCase()}
            </div>
            <div className="user-info">
              <b>{user.name}</b>
              <small>{user.email}</small>
            </div>
            <button className="icon-btn" title="Sign out" onClick={logout}>
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>
      <main className="main-area">
        <header className="topbar">
          <div className="top-left">
            <button
              className="icon-btn mobile-menu"
              onClick={() => setMobile(!mobile)}
            >
              <Menu size={19} />
            </button>
            <div className="breadcrumb">
              Workspace <ChevronRight size={14} /> <b>{page}</b>
            </div>
          </div>
          <div className="top-actions">
            <div className="system-status">
              <span className="pulse" /> Systems operational
            </div>
            <button className="icon-btn" title="Refresh" onClick={refresh}>
              <RefreshCw size={17} />
            </button>
            <button className="icon-btn notification" title="Notifications">
              <Bell size={17} />
              <i />
            </button>
            <div className="top-avatar">
              {(user.name || "U").slice(0, 1).toUpperCase()}
            </div>
          </div>
        </header>
        <div className="content">
          {err && (
            <div className="alert error-msg">
              <span>{err}</span>
              <button onClick={() => setErr("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {notice && (
            <div className="alert success-msg">
              <Check size={16} />
              {notice}
              <button onClick={() => setNotice("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {page === "AI Copilot" && <Copilot token={token} />}
          {page === "Overview" && (
            <>
              <div className="page-heading">
                <div>
                  <div className="eyebrow">YOUR CAMPAIGN WORKSPACE</div>
                  <h1>
                    Good to see you, {user.name.split(" ")[0]}{" "}
                    <span className="wave">✦</span>
                  </h1>
                  <p>Your campaign intelligence, all in one place.</p>
                </div>
                <div className="heading-actions">
                  <button
                    className="secondary-btn"
                    onClick={() => setPage("Reports")}
                  >
                    <FileBarChart size={16} /> View reports
                  </button>
                  <button
                    className="primary-btn"
                    onClick={() => run()}
                    disabled={busy}
                  >
                    <Play size={16} />
                    {busy ? "Running agent…" : "Run campaign agent"}
                  </button>
                </div>
              </div>
              <div className="hero-banner">
                <div className="hero-content">
                  <div className="hero-kicker">
                    <Sparkles size={14} /> CAMPAIGN INTELLIGENCE ENGINE
                  </div>
                  <h2>
                    Turn campaign signals
                    <br />
                    into <span>confident decisions.</span>
                  </h2>
                  <p>
                    Analyze performance, protect client metrics, and direct
                    budget where evidence says it belongs.
                  </p>
                  <button
                    className="hero-link"
                    onClick={() => setPage("Decision Studio")}
                  >
                    Open decision studio <ArrowRight size={16} />
                  </button>
                </div>
                <div className="hero-visual">
                  <div className="hero-ring ring-a" />
                  <div className="hero-ring ring-b" />
                  <div className="hero-core">
                    <BrainCircuit size={38} />
                  </div>
                  <div className="float-chip chip-one">
                    <TrendingUp size={14} /> Performance signals
                  </div>
                  <div className="float-chip chip-two">
                    <ShieldCheck size={14} /> Guardrails active
                  </div>
                  <div className="float-chip chip-three">
                    <Zap size={14} /> AI insights
                  </div>
                </div>
                <div className="hero-glow" />
              </div>
              <div className="section-head">
                <div>
                  <h3>Workspace at a glance</h3>
                  <p>Live snapshot from your challenge dataset</p>
                </div>
                <span className="live-label">
                  <span className="pulse" /> LIVE DATA
                </span>
              </div>
              <div className="stat-grid">
                <Stat
                  icon={BriefcaseBusiness}
                  label="Active campaigns"
                  value={stats.campaigns ?? "—"}
                  sub="Across client portfolio"
                  tone="blue"
                />
                <Stat
                  icon={ClipboardList}
                  label="Decision requests"
                  value={stats.requests ?? "—"}
                  sub="Scored campaign cases"
                  tone="violet"
                />
                <Stat
                  icon={Wallet}
                  label="Budget under review"
                  value={fmtMoney(stats.budget_under_review)}
                  sub="Total requested budget"
                  tone="green"
                />
                <Stat
                  icon={FileCheck2}
                  label="Plans generated"
                  value={stats.generated_cases ?? 0}
                  sub={
                    stats.requests
                      ? `${Math.round(((stats.generated_cases || 0) / stats.requests) * 100)}% of all requests`
                      : "Run the agent to generate"
                  }
                  tone="orange"
                />
              </div>
              <div className="overview-grid">
                <div className="panel performance-panel">
                  <div className="panel-head">
                    <div>
                      <h3>Portfolio coverage</h3>
                      <p>Campaign request processing status</p>
                    </div>
                    <button
                      className="link-btn"
                      onClick={() => setPage("Campaigns")}
                    >
                      View all <ArrowRight size={14} />
                    </button>
                  </div>
                  <div className="coverage-wrap">
                    <div className="coverage-chart">
                      <div className="coverage-inner">
                        <strong>
                          {stats.requests
                            ? Math.round(
                                ((stats.generated_cases || 0) /
                                  stats.requests) *
                                  100,
                              )
                            : 0}
                          %
                        </strong>
                        <small>processed</small>
                      </div>
                    </div>
                    <div className="coverage-legend">
                      <div>
                        <span className="legend-dot dot-cyan" />
                        <div>
                          <b>{stats.generated_cases || 0}</b>
                          <small>Plans generated</small>
                        </div>
                      </div>
                      <div>
                        <span className="legend-dot dot-muted" />
                        <div>
                          <b>
                            {Math.max(
                              0,
                              (stats.requests || 0) -
                                (stats.generated_cases || 0),
                            )}
                          </b>
                          <small>Awaiting analysis</small>
                        </div>
                      </div>
                      <div>
                        <span className="legend-dot dot-violet" />
                        <div>
                          <b>{stats.campaigns || 0}</b>
                          <small>Client campaigns</small>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="panel-footer">
                    <span>
                      <ShieldCheck size={14} /> Evidence-first recommendations
                    </span>
                    <span>Dataset connected</span>
                  </div>
                </div>
                <div className="panel quick-panel">
                  <div className="panel-head">
                    <div>
                      <h3>Quick actions</h3>
                      <p>Move your work forward</p>
                    </div>
                    <Zap size={18} className="muted-icon" />
                  </div>
                  <Quick
                    icon={BrainCircuit}
                    title="Analyze all requests"
                    desc="Generate campaign plans for all 500 cases"
                    onClick={() => run()}
                    busy={busy}
                  />
                  <Quick
                    icon={FolderSearch}
                    title="Explore evidence"
                    desc="Review campaign briefs and source records"
                    onClick={() => setPage("Evidence Vault")}
                  />
                  <Quick
                    icon={FileBarChart}
                    title="Prepare submission"
                    desc="Review generated output and evaluation"
                    onClick={() => setPage("Reports")}
                  />
                </div>
              </div>
              <div className="panel table-panel">
                <div className="panel-head">
                  <div>
                    <h3>Recent decision requests</h3>
                    <p>Latest requests from the campaign archive</p>
                  </div>
                  <button
                    className="link-btn"
                    onClick={() => setPage("Campaigns")}
                  >
                    All requests <ArrowRight size={14} />
                  </button>
                </div>
                <CaseTable cases={cases.slice(0, 6)} openCase={openCase} />
              </div>
            </>
          )}
          {page === "Campaigns" && (
            <>
              <PageHead
                title="Campaign portfolio"
                desc="Explore the scored requests and the client campaigns behind them."
                action={
                  <button
                    className="primary-btn"
                    onClick={() => run()}
                    disabled={busy}
                  >
                    <Play size={16} />
                    {busy ? "Running…" : "Generate all plans"}
                  </button>
                }
              />
              <div className="stat-grid compact">
                <Stat
                  icon={BriefcaseBusiness}
                  label="Campaigns"
                  value={stats.campaigns ?? "—"}
                  sub="Unique clients"
                  tone="blue"
                />
                <Stat
                  icon={ClipboardList}
                  label="Requests"
                  value={cases.length}
                  sub="Decision records"
                  tone="violet"
                />
                <Stat
                  icon={Check}
                  label="Generated"
                  value={stats.generated_cases || 0}
                  sub="Plans in output.csv"
                  tone="green"
                />
                <Stat
                  icon={Wallet}
                  label="Unallocated"
                  value={fmtMoney(stats.unallocated_budget)}
                  sub="Budget held back"
                  tone="orange"
                />
              </div>
              <div className="panel table-panel">
                <div className="filter-row">
                  <div className="search-field">
                    <Search size={16} />
                    <input
                      placeholder="Search case, campaign or question…"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                    />
                  </div>
                  <select
                    value={campaignFilter}
                    onChange={(e) => setCampaignFilter(e.target.value)}
                  >
                    <option value="">All campaigns</option>
                    {campaigns.map((c) => (
                      <option key={c}>{c}</option>
                    ))}
                  </select>
                  <span className="result-count">
                    {filtered.length} requests
                  </span>
                </div>
                <CaseTable cases={filtered} openCase={openCase} />
              </div>
            </>
          )}
          {page === "Decision Studio" && (
            <>
              <PageHead
                title="Decision studio"
                desc="Run evidence-grounded campaign decisions with transparent constraints."
                action={
                  <button
                    className="primary-btn"
                    onClick={() => run()}
                    disabled={busy}
                  >
                    <Sparkles size={16} />
                    {busy ? "Analyzing portfolio…" : "Run AI decision engine"}
                  </button>
                }
              />
              <div className="studio-grid">
                <div className="panel studio-main">
                  <div className="studio-symbol">
                    <BrainCircuit size={26} />
                  </div>
                  <div className="eyebrow">AUTONOMOUS CAMPAIGN PLANNING</div>
                  <h2>
                    From evidence to
                    <br />
                    <span>allocation strategy.</span>
                  </h2>
                  <p>
                    The engine joins eligible market scopes, campaign ads,
                    delivery reports, outcome snapshots, secondary guardrails,
                    spend caps and A/B evidence before creating a plan.
                  </p>
                  <div className="pipeline">
                    {[
                      ["01", "Retrieve", "Briefs & source records"],
                      ["02", "Validate", "Cutoff, eligibility & limits"],
                      ["03", "Evaluate", "Primary & secondary metrics"],
                      ["04", "Recommend", "Budget & creative actions"],
                      ["05", "Export", "Structured campaign plans"],
                    ].map(([n, t, d], i) => (
                      <div className="pipeline-step" key={n}>
                        <div className="pipeline-num">{n}</div>
                        <div>
                          <b>{t}</b>
                          <small>{d}</small>
                        </div>
                        {i < 4 && <ChevronRight size={15} />}
                      </div>
                    ))}
                  </div>
                  <button
                    className="primary-btn wide"
                    onClick={() => run()}
                    disabled={busy}
                  >
                    <Play size={16} />
                    {busy ? "Processing requests…" : "Generate campaign plans"}
                  </button>
                </div>
                <div className="studio-side">
                  <div className="panel guardrail-panel">
                    <div className="panel-head">
                      <div>
                        <h3>Decision guardrails</h3>
                        <p>Always-on validation rules</p>
                      </div>
                      <ShieldCheck size={18} />
                    </div>
                    {[
                      ["Cutoff-aware evidence", "No future-dated reports"],
                      ["Scope eligibility", "Only approved placements"],
                      ["Budget reconciliation", "No overspending"],
                      ["Metric protection", "Respect secondary limits"],
                      ["Evidence references", "Traceable source IDs"],
                    ].map(([a, b]) => (
                      <div className="guardrail" key={a}>
                        <Check size={15} />
                        <div>
                          <b>{a}</b>
                          <small>{b}</small>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="panel run-panel">
                    <div className="run-icon">
                      <Activity size={19} />
                    </div>
                    <div>
                      <b>{stats.generated_cases || 0} plans generated</b>
                      <p>of {stats.requests || 500} scored decision requests</p>
                      <div className="mini-progress">
                        <i
                          style={{
                            width: `${stats.requests ? Math.min(100, ((stats.generated_cases || 0) / stats.requests) * 100) : 0}%`,
                          }}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div className="panel table-panel">
                <div className="panel-head">
                  <div>
                    <h3>Inspect a decision</h3>
                    <p>
                      Select any case to see its current evidence-based
                      recommendation.
                    </p>
                  </div>
                </div>
                <div className="filter-row">
                  <div className="search-field">
                    <Search size={16} />
                    <input
                      placeholder="Find case ID or campaign…"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                    />
                  </div>
                  <span className="result-count">
                    {filtered.length} available
                  </span>
                </div>
                <CaseTable cases={filtered.slice(0, 10)} openCase={openCase} />
              </div>
            </>
          )}
          {page === "Creative Lab" && (
            <>
              <PageHead
                title="Creative intelligence"
                desc="Review campaign creative inventories and turn observed performance into testable ideas."
              />
              <div className="creative-intro">
                <div className="creative-big">
                  <Image size={24} />
                  <div>
                    <h3>Creative signals, grounded in evidence</h3>
                    <p>
                      CampaignPilot retrieves the ad copy, CTA, linked media
                      path and available video-segment records. It avoids
                      inventing visual observations when assets have not been
                      inspected.
                    </p>
                  </div>
                </div>
                <div className="creative-metrics">
                  <b>{stats.evidence_sources || 0}</b>
                  <small>Evidence records indexed</small>
                </div>
              </div>
              <div className="brief-grid">
                {briefs.slice(0, 12).map((b) => (
                  <div className="brief-card" key={b.name}>
                    <div className="brief-icon">
                      <Layers3 size={18} />
                    </div>
                    <b>{b.name.replaceAll("-", " ")}</b>
                    <p>{b.content.slice(0, 150).replace(/[#*`]/g, " ")}…</p>
                    <button
                      className="link-btn"
                      onClick={() => {
                        setSelected("brief:" + b.name);
                        setDetail({ brief: b });
                      }}
                    >
                      Read brief <ArrowRight size={14} />
                    </button>
                  </div>
                ))}
              </div>
              <div className="section-head media-head">
                <div>
                  <h3>Creative asset library</h3>
                  <p>
                    Local image and video files supplied with the campaign
                    dataset.
                  </p>
                </div>
                <span className="live-label">{media.length} ASSETS</span>
              </div>
              <div className="media-grid">
                {media.slice(0, 24).map((m, i) => (
                  <div className="media-card" key={m.url}>
                    {m.type === "video" ? (
                      <video src={m.url} controls preload="metadata" />
                    ) : (
                      <img src={m.url} loading="lazy" />
                    )}
                    <div>
                      <b>{m.campaign.replaceAll("-", " ")}</b>
                      <small>
                        {m.type.toUpperCase()} · {m.name}
                      </small>
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
          {page === "Experiments" && (
            <>
              <PageHead
                title="Experiments & A/B tests"
                desc="Understand what changed, what stayed fixed, and what the evidence can support."
              />
              <div className="stat-grid compact">
                <Stat
                  icon={FlaskConical}
                  label="Completed comparisons"
                  value="Evidence linked"
                  sub="Retrieved per case cutoff"
                  tone="violet"
                />
                <Stat
                  icon={Target}
                  label="Test discipline"
                  value="1 variable"
                  sub="Isolate the creative change"
                  tone="blue"
                />
                <Stat
                  icon={ShieldCheck}
                  label="Guardrails"
                  value="Always on"
                  sub="Primary + secondary metrics"
                  tone="green"
                />
                <Stat
                  icon={Clock3}
                  label="Decision timing"
                  value="Cutoff aware"
                  sub="No future leakage"
                  tone="orange"
                />
              </div>
              <div className="panel info-panel">
                <div className="info-icon">
                  <FlaskConical size={21} />
                </div>
                <div>
                  <h3>Controlled testing framework</h3>
                  <p>
                    Completed A/B arms are retrieved through their delivery IDs
                    and filtered by the request's <code>as_of</code> date.
                    Proposed tests vary one creative element while holding
                    audience, placement, offer and measurement window fixed. The
                    engine marks comparisons as analyzed or proposed rather than
                    presenting a proposed test as completed evidence.
                  </p>
                </div>
              </div>
              <div className="panel table-panel">
                <div className="panel-head">
                  <div>
                    <h3>Cases with comparison evidence</h3>
                    <p>
                      Open a case to inspect the linked arms and evidence
                      references.
                    </p>
                  </div>
                </div>
                <CaseTable
                  cases={cases
                    .filter((c) => c.status === "generated")
                    .slice(0, 12)}
                  openCase={openCase}
                />
              </div>
            </>
          )}
          {page === "Evidence Vault" && (
            <>
              <PageHead
                title="Evidence vault"
                desc="Your source-of-truth library for campaign briefs and structured performance data."
              />
              <div className="evidence-grid">
                <EvidenceTile
                  icon={BriefcaseBusiness}
                  title="Campaign briefs"
                  count={`${briefs.length} files`}
                  desc="Client objectives, qualifying events, audiences and constraints."
                />
                <EvidenceTile
                  icon={Globe2}
                  title="Market scopes"
                  count="SQLite"
                  desc="Eligible regions, placements, audiences and spend caps."
                />
                <EvidenceTile
                  icon={Activity}
                  title="Delivery & outcomes"
                  count="SQLite"
                  desc="Impressions, spend, engagement and qualifying event reports."
                />
                <EvidenceTile
                  icon={ShieldCheck}
                  title="Secondary guardrails"
                  count="SQLite"
                  desc="Metric numerator, denominator, reporting and settlement dates."
                />
                <EvidenceTile
                  icon={FlaskConical}
                  title="A/B comparisons"
                  count="SQLite"
                  desc="Arms, changed elements and held-fixed design notes."
                />
                <EvidenceTile
                  icon={Image}
                  title="Creative media"
                  count="Local assets"
                  desc="Campaign images, videos, ad copy and segment metrics."
                />
              </div>
              <div className="panel brief-list">
                <div className="panel-head">
                  <div>
                    <h3>Campaign brief library</h3>
                    <p>Click a client brief to inspect the source content.</p>
                  </div>
                  <span className="live-label">{briefs.length} LOADED</span>
                </div>
                {briefs.map((b) => (
                  <button
                    className="brief-row"
                    key={b.name}
                    onClick={() => setDetail({ brief: b })}
                  >
                    <div className="brief-icon small">
                      <FileCheck2 size={16} />
                    </div>
                    <div>
                      <b>{b.name.replaceAll("-", " ")}</b>
                      <small>Markdown · campaign brief</small>
                    </div>
                    <ArrowRight size={16} />
                  </button>
                ))}
              </div>
            </>
          )}
          {page === "Analytics" && (
            <>
              <PageHead
                title="Portfolio analytics"
                desc="A live view of the challenge workload and budget exposure."
              />
              <div className="stat-grid compact">
                <Stat
                  icon={Wallet}
                  label="Total budget"
                  value={fmtMoney(stats.budget_under_review)}
                  sub="Across 500 requests"
                  tone="blue"
                />
                <Stat
                  icon={TrendingUp}
                  label="Allocated"
                  value={fmtMoney(stats.allocated_budget)}
                  sub="From generated output"
                  tone="green"
                />
                <Stat
                  icon={ShieldCheck}
                  label="Held unallocated"
                  value={fmtMoney(stats.unallocated_budget)}
                  sub="Unsupported spend withheld"
                  tone="violet"
                />
                <Stat
                  icon={Gauge}
                  label="Plan coverage"
                  value={`${stats.requests ? Math.round(((stats.generated_cases || 0) / stats.requests) * 100) : 0}%`}
                  sub="Requests with output rows"
                  tone="orange"
                />
              </div>
              <div className="analytics-grid">
                <div className="panel chart-panel">
                  <div className="panel-head">
                    <div>
                      <h3>Budget by campaign</h3>
                      <p>Sum of requested budget across cases</p>
                    </div>
                  </div>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart
                      data={(analytics?.campaign_budgets || [])
                        .slice(0, 12)
                        .map((c) => ({
                          name: c.campaign.replace("campaign_", "C-"),
                          budget: c.budget,
                        }))}
                      margin={{ top: 12, right: 10, left: 0, bottom: 20 }}
                    >
                      <CartesianGrid
                        strokeDasharray="3 3"
                        stroke="#202a3b"
                        vertical={false}
                      />
                      <XAxis
                        dataKey="name"
                        stroke="#748197"
                        tick={{ fontSize: 11 }}
                      />
                      <YAxis stroke="#748197" tick={{ fontSize: 11 }} />
                      <Tooltip
                        contentStyle={{
                          background: "#111a2a",
                          border: "1px solid #29354a",
                          borderRadius: 10,
                          color: "#fff",
                        }}
                      />
                      <Bar
                        dataKey="budget"
                        fill="#6c75ee"
                        radius={[5, 5, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                  <small className="chart-note">
                    Actual requested budget totals aggregated from
                    marketing_requests.csv.
                  </small>
                </div>
                <div className="panel chart-panel">
                  <div className="panel-head">
                    <div>
                      <h3>Processing coverage</h3>
                      <p>Generated versus awaiting analysis</p>
                    </div>
                  </div>
                  <div className="donut-holder">
                    <div
                      className="donut"
                      style={{
                        "--progress": `${stats.requests ? (stats.generated_cases / stats.requests) * 100 : 0}%`,
                      }}
                    >
                      <div>
                        <b>{stats.generated_cases || 0}</b>
                        <small>Generated</small>
                      </div>
                    </div>
                  </div>
                  <div className="donut-legend">
                    <span>
                      <i className="legend-dot dot-cyan" /> Generated (
                      {stats.generated_cases || 0})
                    </span>
                    <span>
                      <i className="legend-dot dot-muted" /> Pending (
                      {Math.max(
                        0,
                        (stats.requests || 0) - (stats.generated_cases || 0),
                      )}
                      )
                    </span>
                  </div>
                </div>
              </div>
            </>
          )}
          {page === "Reports" && (
            <>
              <PageHead
                title="Reports & submissions"
                desc="Review generated artifacts and prepare the challenge submission package."
                action={
                  <button
                    className="secondary-btn"
                    onClick={() => run()}
                    disabled={busy}
                  >
                    <RefreshCw size={15} />
                    {busy ? "Generating…" : "Regenerate output"}
                  </button>
                }
              />
              <div className="submission-banner">
                <div className="submission-icon">
                  <FileCheck2 size={25} />
                </div>
                <div>
                  <div className="eyebrow">SUBMISSION READINESS</div>
                  <h2>
                    {stats.generated_cases === 500
                      ? "All request rows generated"
                      : "Output generation required"}
                  </h2>
                  <p>
                    {stats.generated_cases || 0} of {stats.requests || 500}{" "}
                    scored requests currently have output rows. Run the agent,
                    inspect the evaluator, then verify the challenge's final
                    upload requirements.
                  </p>
                </div>
                <button
                  className="primary-btn"
                  onClick={() => run()}
                  disabled={busy}
                >
                  <Play size={15} /> Run full dataset
                </button>
              </div>
              <div className="report-grid">
                <ReportCard
                  icon={Download}
                  title="output.csv"
                  desc="Campaign plans in the required eight-column schema."
                  status={
                    stats.generated_cases === 500 ? "Generated" : "Not complete"
                  }
                  action={async () => {
                    try {
                      const r = await fetch(API + "/output/download", {
                        headers: { Authorization: "Bearer " + token },
                      });
                      if (!r.ok) throw new Error("Generate output first.");
                      const blob = await r.blob();
                      const a = document.createElement("a");
                      a.href = URL.createObjectURL(blob);
                      a.download = "output.csv";
                      a.click();
                      URL.revokeObjectURL(a.href);
                    } catch (e) {
                      setErr(e.message);
                    }
                  }}
                />
                <ReportCard
                  icon={FileBarChart}
                  title="Evaluation report"
                  desc="Per-case verdicts and evidence/decision validation."
                  status="Needs full run"
                  action={() =>
                    setNotice(
                      "Run the full dataset and review code/evaluation/evaluation.md before submission.",
                    )
                  }
                />
                <ReportCard
                  icon={Activity}
                  title="Usage report"
                  desc="Model calls, tokens and estimated costs from actual usage."
                  status="Not measured"
                  action={() =>
                    setNotice(
                      "No model token/cost telemetry has been fabricated. Add provider usage records after an actual Gemini run.",
                    )
                  }
                />
                <ReportCard
                  icon={MessageSquareText}
                  title="Chat transcript ZIP"
                  desc="Append-only development log and coding-agent trace export."
                  status="Manual export required"
                  action={() =>
                    setNotice(
                      "The challenge requires authentic session traces. This package does not fabricate them.",
                    )
                  }
                />
              </div>
              <div className="panel run-history">
                <div className="panel-head">
                  <div>
                    <h3>Recent agent runs</h3>
                    <p>Execution history recorded in the local workspace</p>
                  </div>
                </div>
                {runs.length ? (
                  runs.slice(0, 10).map((r) => (
                    <div className="run-row" key={r.id}>
                      <div className="run-status">
                        <Check size={15} />
                      </div>
                      <div>
                        <b>{r.case_id}</b>
                        <small>{r.summary}</small>
                      </div>
                      <span>{new Date(r.created_at).toLocaleString()}</span>
                      <badge className="status-pill">{r.status}</badge>
                    </div>
                  ))
                ) : (
                  <div className="empty-state">
                    <Activity size={22} />
                    <b>No runs yet</b>
                    <span>
                      Run the agent to create your first campaign plan.
                    </span>
                  </div>
                )}
              </div>
            </>
          )}
          {page === "Profile & Access" && (
            <>
              <PageHead
                title="Team & access"
                desc="Manage the local workspace account and session."
              />
              <div className="panel settings-card">
                <div className="settings-profile">
                  <div className="profile-large">
                    {user.name.slice(0, 1).toUpperCase()}
                  </div>
                  <div>
                    <h3>{user.name}</h3>
                    <p>{user.email}</p>
                    <span className="live-label">LOCAL WORKSPACE OWNER</span>
                  </div>
                </div>
                <div className="settings-row">
                  <div>
                    <b>Authentication</b>
                    <small>
                      Local account with PBKDF2 password hashing and signed
                      session token.
                    </small>
                  </div>
                  <ShieldCheck size={18} />
                </div>
                <div className="settings-row">
                  <div>
                    <b>Session</b>
                    <small>
                      Sign out of this browser to end your current session.
                    </small>
                  </div>
                  <button className="secondary-btn" onClick={logout}>
                    <LogOut size={15} /> Sign out
                  </button>
                </div>
              </div>
            </>
          )}
          {page === "Settings" && (
            <>
              <PageHead
                title="Workspace settings"
                desc="Application environment, data connection and security information."
              />
              <div className="settings-grid">
                <div className="panel settings-card">
                  <div className="panel-head">
                    <div>
                      <h3>Data environment</h3>
                      <p>Connected local challenge resources</p>
                    </div>
                    <span className="live-label">
                      <span className="pulse" /> CONNECTED
                    </span>
                  </div>
                  {[
                    ["Marketing requests", "500 scored rows"],
                    ["Campaign briefs", "30 client files"],
                    ["Evidence databases", "8 SQLite sources"],
                    ["Creative library", "Local media assets"],
                    ["Output destination", "Repository root / output.csv"],
                  ].map(([a, b]) => (
                    <div className="settings-row" key={a}>
                      <div>
                        <b>{a}</b>
                        <small>{b}</small>
                      </div>
                      <Check size={17} className="green-text" />
                    </div>
                  ))}
                </div>
                <div className="panel settings-card">
                  <div className="panel-head">
                    <div>
                      <h3>Security & privacy</h3>
                      <p>Local-first development setup</p>
                    </div>
                    <ShieldCheck size={18} />
                  </div>
                  <div className="security-note">
                    <ShieldCheck size={19} />
                    <p>
                      API keys stay in your local <code>.env</code> file. Never
                      commit or include credentials in submission archives.
                    </p>
                  </div>
                  <div className="security-note">
                    <LockIcon />
                    <p>
                      Passwords are stored as PBKDF2-HMAC-SHA256 hashes. This
                      local prototype is not a production multi-tenant identity
                      service.
                    </p>
                  </div>
                </div>
              </div>
            </>
          )}
        </div>
      </main>
      {selected && detail && (
        <div
          className="modal-backdrop"
          onClick={() => {
            setSelected(null);
            setDetail(null);
          }}
        >
          <div className="detail-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-head">
              <div>
                <div className="eyebrow">
                  {detail.brief ? "CAMPAIGN BRIEF" : "DECISION DETAIL"}
                </div>
                <h2>
                  {detail.brief
                    ? detail.brief.name.replaceAll("-", " ")
                    : selected}
                </h2>
              </div>
              <button
                className="icon-btn"
                onClick={() => {
                  setSelected(null);
                  setDetail(null);
                }}
              >
                <X size={18} />
              </button>
            </div>
            {detail.brief ? (
              <pre className="brief-content">{detail.brief.content}</pre>
            ) : (
              <>
                <div className="case-question">{detail.request.question}</div>
                <div className="detail-kpis">
                  <div>
                    <small>Budget</small>
                    <b>{fmtMoney(detail.request.budget_usd)}</b>
                  </div>
                  <div>
                    <small>Decision cutoff</small>
                    <b>{detail.request.as_of}</b>
                  </div>
                  <div>
                    <small>Eligible scopes</small>
                    <b>
                      {
                        detail.evidence.scopes.filter((s) => s.eligible === 1)
                          .length
                      }
                    </b>
                  </div>
                  <div>
                    <small>Campaign ads</small>
                    <b>{detail.evidence.ads.length}</b>
                  </div>
                </div>
                <div className="detail-section">
                  <h3>Recommended allocation</h3>
                  {detail.plan.allocations_json.length ? (
                    detail.plan.allocations_json.map((a, i) => (
                      <div className="allocation-row" key={i}>
                        <div>
                          <b>{a.ad_variant_id}</b>
                          <small>{a.scope.scope_id}</small>
                        </div>
                        <strong>{fmtMoney(a.allocation_usd)}</strong>
                      </div>
                    ))
                  ) : (
                    <div className="empty-state">
                      No spend supported by current evidence.
                    </div>
                  )}
                  <div className="unallocated-row">
                    <span>Unallocated budget</span>
                    <b>{fmtMoney(detail.plan.unallocated_budget_usd)}</b>
                  </div>
                </div>
                <div className="detail-section">
                  <h3>Decision rationale</h3>
                  <p>{detail.plan.rationale}</p>
                </div>
                <div className="detail-section">
                  <h3>Metric evidence</h3>
                  {detail.plan.decision_metrics_json.slice(0, 8).map((m, i) => (
                    <div className="metric-row" key={i}>
                      <div>
                        <b>
                          {m.ad_variant_id} · {m.scope.scope_id}
                        </b>
                        <small>
                          {m.primary.name}: {m.primary.value ?? "—"} (
                          {m.primary.status})
                        </small>
                      </div>
                      <span
                        className={
                          "metric-status " +
                          (m.secondary.meets_limit === true
                            ? "good"
                            : m.secondary.meets_limit === false
                              ? "bad"
                              : "pending")
                        }
                      >
                        {m.secondary.status}
                      </span>
                    </div>
                  ))}
                </div>
                <div className="detail-section">
                  <h3>Creative & experiments</h3>
                  {detail.plan.creative_recommendations_json.map((x, i) => (
                    <p key={i}>
                      {x.element}: {x.proposed_change}
                    </p>
                  ))}
                  {detail.plan.comparisons_json.map((x, i) => (
                    <p key={i}>
                      <b>{x.status}</b> · {x.finding || x.decision_rule}
                    </p>
                  ))}
                </div>
                <div className="modal-actions">
                  <button
                    className="secondary-btn"
                    onClick={() => run(selected)}
                    disabled={busy}
                  >
                    <RefreshCw size={15} /> Regenerate case
                  </button>
                  <button
                    className="primary-btn"
                    onClick={() => {
                      setSelected(null);
                      setDetail(null);
                      setPage("Reports");
                    }}
                  >
                    Review reports <ArrowRight size={15} />
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function Copilot({ token }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hi! I’m CampaignPilot AI. Ask me about campaign performance, budget decisions, guardrails, creative tests, or a specific case such as case_01. I’ll ground my answers in the local campaign evidence and tell you when information is missing.",
    },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function send(text = input) {
    const prompt = text.trim();
    if (!prompt || busy) return;
    const next = [...messages, { role: "user", content: prompt }];
    setMessages(next);
    setInput("");
    setBusy(true);
    setError("");
    try {
      const history = next
        .slice(-8)
        .map((m) => ({ role: m.role, content: m.content }));
      const d = await api("/copilot/chat", token, {
        method: "POST",
        body: JSON.stringify({ message: prompt, history }),
      });
      setMessages((v) => [
        ...v,
        {
          role: "assistant",
          content: d.answer,
          sources: d.sources || [],
          cases: d.cases || [],
          provider: d.provider || d.model || "Local fallback",
        },
      ]);
    } catch (e) {
      setError(e.message);
      setMessages((v) => [
        ...v,
        {
          role: "assistant",
          content:
            "I could not complete that request. Check the backend and configured AI providers, then try again.",
        },
      ]);
    } finally {
      setBusy(false);
    }
  }
  const suggestions = [
    "Analyze Starbucks case_01 and explain the budget decision.",
    "Which evidence should I check before increasing campaign spend?",
    "Explain the difference between confirmed and pending metrics.",
    "Suggest a creative test supported by the campaign data.",
  ];
  return (
    <div className="copilot-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">CAMPAIGN INTELLIGENCE ASSISTANT</div>
          <h1>AI Marketing Copilot</h1>
          <p>
            Ask questions in natural language. Answers are grounded in your
            campaign dataset and decision evidence.
          </p>
        </div>
        <div className="copilot-model">
          <span className="pulse" /> Multi-provider AI · automatic fallback
        </div>
      </div>
      <div className="copilot-layout">
        <section className="panel copilot-chat">
          <div className="copilot-chat-head">
            <div className="copilot-avatar">
              <BrainCircuit size={21} />
            </div>
            <div>
              <b>CampaignPilot Copilot</b>
              <small>Evidence-aware marketing assistant</small>
            </div>
            <span className="copilot-online">ONLINE</span>
          </div>
          <div className="copilot-messages">
            {messages.map((m, i) => (
              <div
                className={
                  "copilot-message " +
                  (m.role === "user" ? "user" : "assistant")
                }
                key={i}
              >
                <div className="copilot-message-icon">
                  {m.role === "user" ? (
                    <Users size={15} />
                  ) : (
                    <Sparkles size={15} />
                  )}
                </div>
                <div className="copilot-bubble">
                  <div className="copilot-role">
                    {m.role === "user" ? "YOU" : "CAMPAIGNPILOT AI"}
                  </div>
                  <div className="copilot-text">{m.content}</div>
                  {m.provider && (
                    <div className="copilot-sources">
                      <b>Response provider: {m.provider}</b>
                    </div>
                  )}
                  {m.sources?.length > 0 && (
                    <div className="copilot-sources">
                      <b>Evidence references</b>
                      <div>
                        {m.sources.slice(0, 12).map((x) => (
                          <code key={x}>{x}</code>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {busy && (
              <div className="copilot-thinking">
                <span />
                <span />
                <span /> Reviewing campaign evidence…
              </div>
            )}
          </div>
          {error && <div className="copilot-error">{error}</div>}
          <form
            className="copilot-composer"
            onSubmit={(e) => {
              e.preventDefault();
              send();
            }}
          >
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  send();
                }
              }}
              placeholder="Ask about a campaign, budget, metric, advertisement or experiment…"
              rows={2}
            />
            <button className="primary-btn" disabled={busy || !input.trim()}>
              {busy ? "Thinking…" : "Send"} <Send size={15} />
            </button>
          </form>
          <div className="copilot-footnote">
            <ShieldCheck size={13} /> Evidence-grounded responses · Your API key
            stays on the backend · Verify recommendations before acting
          </div>
        </section>
        <aside className="copilot-side">
          <div className="panel copilot-suggestions">
            <div className="panel-head">
              <div>
                <h3>Try asking</h3>
                <p>Example prompts to get started</p>
              </div>
              <Sparkles size={17} />
            </div>
            {suggestions.map((x, i) => (
              <button
                className="copilot-suggestion"
                key={i}
                onClick={() => send(x)}
                disabled={busy}
              >
                {x}
                <ArrowRight size={14} />
              </button>
            ))}
          </div>
          <div className="panel copilot-boundaries">
            <h3>What Copilot can do</h3>
            <ul>
              <li>Explain campaign requests and evidence.</li>
              <li>Summarise existing decision plans.</li>
              <li>Discuss spend caps and metric guardrails.</li>
              <li>Suggest tests using supplied creative evidence.</li>
            </ul>
            <div className="copilot-note">
              Copilot answers questions; it does not execute ad-platform changes
              or approve spend.
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}

function Stat({ icon: Icon, label, value, sub, tone }) {
  return (
    <div className="stat-card">
      <div className={"stat-icon " + tone}>
        <Icon size={19} />
      </div>
      <div className="stat-copy">
        <small>{label}</small>
        <strong>{value}</strong>
        <span>{sub}</span>
      </div>
      <MoreHorizontal size={17} className="stat-more" />
    </div>
  );
}
function PageHead({ title, desc, action }) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">CAMPAIGNPILOT WORKSPACE</div>
        <h1>{title}</h1>
        <p>{desc}</p>
      </div>
      {action && <div className="heading-actions">{action}</div>}
    </div>
  );
}
function Quick({ icon: Icon, title, desc, onClick, busy }) {
  return (
    <button className="quick-row" onClick={onClick}>
      <div className="quick-icon">
        <Icon size={17} />
      </div>
      <div>
        <b>{title}</b>
        <small>{desc}</small>
      </div>
      <ArrowRight size={16} />
    </button>
  );
}
function CaseTable({ cases, openCase }) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th>CASE ID</th>
            <th>CAMPAIGN</th>
            <th>OBJECTIVE</th>
            <th>AS OF</th>
            <th>BUDGET</th>
            <th>STATUS</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {cases.map((c) => (
            <tr key={c.case_id} onClick={() => openCase(c.case_id)}>
              <td>
                <b className="case-id">{c.case_id}</b>
              </td>
              <td>{c.campaign_id}</td>
              <td>
                <span className="objective-tag">
                  {c.objective || "Campaign goal"}
                </span>
              </td>
              <td>{c.as_of}</td>
              <td>{fmtMoney(c.budget_usd)}</td>
              <td>
                <span
                  className={
                    "status " +
                    (c.status === "generated"
                      ? "status-done"
                      : "status-pending")
                  }
                >
                  <i />
                  {c.status === "generated" ? "Generated" : "Pending"}
                </span>
              </td>
              <td>
                <ChevronRight size={16} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!cases.length && (
        <div className="empty-state">No matching campaign requests.</div>
      )}
    </div>
  );
}
function EvidenceTile({ icon: Icon, title, count, desc }) {
  return (
    <div className="evidence-tile">
      <div className="evidence-icon">
        <Icon size={19} />
      </div>
      <div>
        <b>{title}</b>
        <small>{count}</small>
        <p>{desc}</p>
      </div>
      <Check size={16} className="green-text" />
    </div>
  );
}
function ReportCard({ icon: Icon, title, desc, status, action }) {
  return (
    <div className="report-card">
      <div className="report-icon">
        <Icon size={19} />
      </div>
      <div>
        <b>{title}</b>
        <p>{desc}</p>
        <span>{status}</span>
      </div>
      <button className="icon-btn" onClick={action}>
        <ArrowRight size={16} />
      </button>
    </div>
  );
}
function LockIcon() {
  return <ShieldCheck size={19} />;
}
function fmtMoney(x) {
  if (x === null || x === undefined || x === "—") return "—";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(Number(x) || 0);
}

createRoot(document.getElementById("root")).render(<App />);
