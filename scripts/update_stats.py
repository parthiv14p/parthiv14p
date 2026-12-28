"""Generate Tokyo Night GitHub Stats, Streak, Activity Graph, and Snake Grid SVGs."""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = "parthiv14p"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg": "#1A1B26",
        "bg_alt": "#16161E",
        "border": "#292E42",
        "divider": "#24283B",
        "text": "#C0CAF5",
        "text_bright": "#FFFFFF",
        "muted": "#7AA2F7",
        "sub": "#565F89",
        "blue": "#7AA2F7",
        "purple": "#BB9AF7",
        "cyan": "#7DCFFF",
        "green": "#9ECE6A",
        "amber": "#E0AF68",
        "red": "#F7768E",
        "track": "#24283B",
        "grid_levels": ["#24283B", "#2E3C64", "#3D59A1", "#7AA2F7", "#BB9AF7"],
        "lang_palette": ["#3572A5", "#E34C26", "#F1E05A", "#7AA2F7", "#3178C6", "#BB9AF7"],
    },
    "light": {
        "bg": "#FFFFFF",
        "bg_alt": "#F4F5FA",
        "border": "#D5D8E4",
        "divider": "#E5E8F0",
        "text": "#2E3440",
        "text_bright": "#11131C",
        "muted": "#2E6BE6",
        "sub": "#6C7393",
        "blue": "#2E6BE6",
        "purple": "#7C4DFF",
        "cyan": "#008299",
        "green": "#3E7B27",
        "amber": "#B4690E",
        "red": "#D13B55",
        "track": "#E6E9F2",
        "grid_levels": ["#EBEDF0", "#B9CEF9", "#7BA5F7", "#3D76EB", "#7C4DFF"],
        "lang_palette": ["#3572A5", "#E34C26", "#D9A400", "#563D7C", "#3178C6", "#7C4DFF"],
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
"""


def fetch_graphql(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-tokyo-night-stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_metrics(raw: dict) -> dict:
    u = raw["data"]["user"]
    repos = u["repositories"]["nodes"]
    stars = sum(int(r.get("stargazerCount", 0)) for r in repos)

    lang_totals: dict[str, int] = {}
    for r in repos:
        for edge in r.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            size = int(edge["size"])
            lang_totals[name] = lang_totals.get(name, 0) + size

    sorted_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)
    top_langs = sorted_langs[:5]
    other = sum(sz for _, sz in sorted_langs[5:])
    if other > 0:
        top_langs.append(("Other", other))

    contrib = u["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    # Longest streak + exact date bounds
    best_len, best_start, best_end = 0, "", ""
    cur_run, run_start = 0, ""
    for d in days:
        if d["contributionCount"] > 0:
            if cur_run == 0:
                run_start = d["date"]
            cur_run += 1
            if cur_run >= best_len:
                best_len = cur_run
                best_start = run_start
                best_end = d["date"]
        else:
            cur_run = 0

    # Current streak (allowing today=0 if yesterday > 0)
    rev = list(reversed(days))
    idx = 1 if rev and rev[0]["contributionCount"] == 0 else 0
    cur_streak = 0
    cur_start, cur_end = "", ""
    while idx < len(rev) and rev[idx]["contributionCount"] > 0:
        if cur_streak == 0:
            cur_end = rev[idx]["date"]
        cur_start = rev[idx]["date"]
        cur_streak += 1
        idx += 1

    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]

    return {
        "public_repos": int(u["repositories"]["totalCount"]),
        "stars": stars,
        "commits": int(contrib["totalCommitContributions"]),
        "prs": int(contrib["totalPullRequestContributions"]),
        "total_contributions": int(cal["totalContributions"]),
        "member_since": (u.get("createdAt") or "2024")[:4],
        "cur_streak": cur_streak,
        "cur_range": f"{fmt_short(cur_start)} – {fmt_short(cur_end)}" if cur_streak else "No active streak",
        "best_streak": best_len,
        "best_range": f"{fmt_short(best_start)} – {fmt_short(best_end)}" if best_len else "—",
        "cal_range": f"{fmt_month_yr(days[0]['date'])} – {fmt_month_yr(days[-1]['date'])}" if days else "Last 12 Months",
        "languages": top_langs,
        "weeks": weeks,
        "weekly_totals": weekly_totals,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"),
    }


def fmt_short(iso_date: str) -> str:
    if not iso_date:
        return ""
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b %d")
    except ValueError:
        return iso_date[:10]


def fmt_month_yr(iso_date: str) -> str:
    if not iso_date:
        return ""
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b %Y")
    except ValueError:
        return iso_date[:10]


def svg_head(w: int, h: int, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'fill="none" shape-rendering="geometricPrecision">\n'
        f"  <defs>\n"
        f"    <style>\n"
        f"      .sans {{ font-family: {FONT_SANS}; }}\n"
        f"      .mono {{ font-family: {FONT_MONO}; }}\n"
        f"    </style>\n"
        f"{defs}"
        f"  </defs>\n"
    )


def build_stats_card(m: dict, theme_name: str, t: dict) -> str:
    w, h = 495, 210
    ring_r = 38
    ring_c = 2 * 3.14159 * ring_r
    pct = min(max(m["total_contributions"] / 150.0, 0.25), 0.92)
    dash_offset = ring_c * (1 - pct)
    grade = "A+" if m["total_contributions"] >= 200 else ("A" if m["total_contributions"] >= 80 else "B+")

    defs = f"""    <linearGradient id="ringGrad_{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="100%" stop-color="{t['purple']}"/>
    </linearGradient>
"""
    rows = [
        ("★", "Total Stars Earned", str(m["stars"]), t["amber"]),
        ("⑂", "Total Commits (1Y)", str(m["commits"]), t["blue"]),
        ("⇪", "Total Contributions", str(m["total_contributions"]), t["green"]),
        ("◫", "Public Repositories", str(m["public_repos"]), t["purple"]),
        ("◈", "Member Since", m["member_since"], t["cyan"]),
    ]

    lines = [
        svg_head(w, h, defs),
        f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>\n',
        f'  <text x="24" y="34" class="sans" font-size="18" font-weight="800" fill="{t["blue"]}">Parthiv\'s GitHub Stats</text>\n',
        f'  <line x1="24" y1="48" x2="{w - 24}" y2="48" stroke="{t["divider"]}" stroke-width="1"/>\n',
    ]

    for idx, (ico, lbl, val, col) in enumerate(rows):
        ry = 76 + idx * 27
        lines.append(
            f'  <text x="24" y="{ry}" class="mono" font-size="13.5" font-weight="700" fill="{col}">{ico}</text>\n'
            f'  <text x="48" y="{ry}" class="sans" font-size="13.5" font-weight="600" fill="{t["text"]}">{escape(lbl)}:</text>\n'
            f'  <text x="315" y="{ry}" text-anchor="end" class="mono" font-size="14" font-weight="700" fill="{t["text_bright"]}">{escape(val)}</text>\n'
        )

    cx, cy = 408, 124
    lines.append(
        f'  <circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="{t["track"]}" stroke-width="7"/>\n'
        f'  <circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="url(#ringGrad_{theme_name})" stroke-width="7" '
        f'stroke-linecap="round" stroke-dasharray="{ring_c:.1f}" stroke-dashoffset="{dash_offset:.1f}" '
        f'transform="rotate(-90 {cx} {cy})">\n'
        f'    <animate attributeName="stroke-dashoffset" from="{ring_c:.1f}" to="{dash_offset:.1f}" dur="1.3s" fill="freeze"/>\n'
        f'  </circle>\n'
        f'  <g>\n'
        f'    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="6s" repeatCount="indefinite"/>\n'
        f'    <circle cx="{cx}" cy="{cy - ring_r}" r="4.2" fill="{t["cyan"]}"/>\n'
        f'  </g>\n'
        f'  <text x="{cx}" y="{cy + 9}" text-anchor="middle" class="sans" font-size="28" font-weight="800" fill="{t["text_bright"]}">{grade}</text>\n'
        f'  <text x="{cx}" y="{cy + 58}" text-anchor="middle" class="mono" font-size="10.5" fill="{t["sub"]}">ACTIVE DEV</text>\n'
        "</svg>\n"
    )
    return "".join(lines)


def build_streak_card(m: dict, theme_name: str, t: dict) -> str:
    w, h = 495, 210
    defs = f"""    <linearGradient id="streakGrad_{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['purple']}"/>
    </linearGradient>
"""
    lines = [
        svg_head(w, h, defs),
        f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>\n',
        # Column dividers
        f'  <line x1="165" y1="26" x2="165" y2="{h - 26}" stroke="{t["divider"]}" stroke-width="1.2"/>\n',
        f'  <line x1="330" y1="26" x2="330" y2="{h - 26}" stroke="{t["divider"]}" stroke-width="1.2"/>\n',
        # Left: Total Contributions
        f'  <text x="82.5" y="88" text-anchor="middle" class="sans" font-size="34" font-weight="800" fill="{t["text_bright"]}">{m["total_contributions"]}</text>\n',
        f'  <text x="82.5" y="118" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{t["blue"]}">Total Contributions</text>\n',
        f'  <text x="82.5" y="142" text-anchor="middle" class="mono" font-size="10.5" fill="{t["sub"]}">{escape(m["cal_range"])}</text>\n',
        # Center: Current Streak Hero Ring + Orbiting Spark + Flickering Flame
        f'  <circle cx="247.5" cy="84" r="40" stroke="{t["track"]}" stroke-width="5.5"/>\n',
        f'  <circle cx="247.5" cy="84" r="40" stroke="url(#streakGrad_{theme_name})" stroke-width="5.5" stroke-dasharray="215 38" stroke-linecap="round" transform="rotate(-70 247.5 84)"/>\n',
        f'  <g>\n',
        f'    <animateTransform attributeName="transform" type="rotate" from="0 247.5 84" to="360 247.5 84" dur="5.5s" repeatCount="indefinite"/>\n',
        f'    <circle cx="247.5" cy="44" r="3.6" fill="{t["cyan"]}"/>\n',
        f'  </g>\n',
        # Flame icon at top of ring with gentle flicker
        f'  <circle cx="247.5" cy="44" r="11" fill="{t["bg"]}"/>\n',
        f'  <path d="M 247.5 34 C 251 39, 254 42, 253 46.5 C 252.2 49.5, 249.8 51.5, 247.5 51.5 C 245.2 51.5, 242.8 49.5, 242 46.5 C 241.5 44, 243.2 41.2, 244.5 39.8 C 244.8 41.8, 246 42.4, 246.5 41 C 247.2 39, 246.8 36.2, 247.5 34 Z" fill="{t["amber"]}">\n',
        f'    <animate attributeName="opacity" values="1;0.65;1" dur="1.6s" repeatCount="indefinite"/>\n',
        f'  </path>\n',
        f'  <text x="247.5" y="95" text-anchor="middle" class="sans" font-size="32" font-weight="800" fill="{t["text_bright"]}">{m["cur_streak"]}</text>\n',
        f'  <text x="247.5" y="148" text-anchor="middle" class="sans" font-size="13.5" font-weight="800" fill="{t["purple"]}">Current Streak</text>\n',
        f'  <text x="247.5" y="170" text-anchor="middle" class="mono" font-size="10.5" fill="{t["sub"]}">{escape(m["cur_range"])}</text>\n',
        # Right: Longest Streak
        f'  <text x="412.5" y="88" text-anchor="middle" class="sans" font-size="34" font-weight="800" fill="{t["text_bright"]}">{m["best_streak"]}</text>\n',
        f'  <text x="412.5" y="118" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{t["green"]}">Longest Streak</text>\n',
        f'  <text x="412.5" y="142" text-anchor="middle" class="mono" font-size="10.5" fill="{t["sub"]}">{escape(m["best_range"])}</text>\n',
        "</svg>\n",
    ]
    return "".join(lines)


def build_activity_card(m: dict, theme_name: str, t: dict) -> str:
    w, h = 1000, 255
    gx, gy, gw, gh = 36, 62, 928, 92
    weekly = m["weekly_totals"] or [0, 0]
    n = len(weekly)
    max_w = max(max(weekly), 5)

    # Compute cumulative trajectory alongside weekly velocity bars
    cum = []
    running = 0
    for val in weekly:
        running += val
        cum.append(running)
    max_c = max(cum[-1] if cum else 1, 1)

    cum_pts = []
    for idx, cval in enumerate(cum):
        px = gx + (idx / max(n - 1, 1)) * gw
        py = gy + gh - (cval / max_c) * (gh - 10)
        cum_pts.append((px, py))

    poly_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in cum_pts)
    area_str = f"M {gx},{gy + gh} L " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in cum_pts) + f" L {gx + gw},{gy + gh} Z"

    peak_idx = max(range(n), key=lambda i: weekly[i])
    peak_val = weekly[peak_idx]
    end_x, end_y = cum_pts[-1]

    defs = f"""    <linearGradient id="areaGrad_{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="{t['blue']}" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="lineGrad_{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="55%" stop-color="{t['blue']}"/>
      <stop offset="100%" stop-color="{t['purple']}"/>
    </linearGradient>
"""
    lines = [
        svg_head(w, h, defs),
        f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>\n',
        f'  <text x="36" y="34" class="sans" font-size="16" font-weight="800" fill="{t["blue"]}">52-Week Contribution Momentum &amp; Top Languages</text>\n',
        f'  <text x="{w - 36}" y="34" text-anchor="end" class="mono" font-size="11.5" fill="{t["sub"]}">Peak {peak_val}/wk  ·  Synced {escape(m["synced_at"])}</text>\n',
    ]

    for row in range(3):
        ry = gy + row * (gh / 2)
        lines.append(f'  <line x1="{gx}" y1="{ry:.1f}" x2="{gx + gw}" y2="{ry:.1f}" stroke="{t["divider"]}" stroke-width="1" stroke-dasharray="3 4"/>\n')

    # Cumulative area + trajectory curve
    lines.append(
        f'  <path d="{area_str}" fill="url(#areaGrad_{theme_name})"/>\n'
        f'  <polyline points="{poly_str}" stroke="url(#lineGrad_{theme_name})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>\n'
    )

    # Weekly velocity bars overlaid along the baseline
    bar_slot = gw / max(n, 1)
    bar_w_px = max(bar_slot * 0.52, 4.0)
    for idx, val in enumerate(weekly):
        if val <= 0:
            continue
        bh = max((val / max_w) * (gh - 12), 5.0)
        bx = gx + idx * bar_slot - bar_w_px / 2
        by = gy + gh - bh
        bcol = t["purple"] if val == peak_val else t["cyan"]
        lines.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w_px:.1f}" height="{bh:.1f}" rx="2" fill="{bcol}" opacity="0.88"/>\n')

    momentum_path = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in cum_pts)
    lines.append(
        f'  <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="4.5" fill="{t["purple"]}" stroke="{t["bg"]}" stroke-width="2"/>\n'
        f'  <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="4.5" fill="none" stroke="{t["purple"]}" stroke-width="1.4">\n'
        f'    <animate attributeName="r" values="4.5;14;4.5" dur="2.6s" repeatCount="indefinite"/>\n'
        f'    <animate attributeName="opacity" values="0.85;0;0.85" dur="2.6s" repeatCount="indefinite"/>\n'
        f'  </circle>\n'
        f'  <circle r="4" fill="{t["cyan"]}" opacity="0.9">\n'
        f'    <animateMotion path="{momentum_path}" dur="5.5s" repeatCount="indefinite"/>\n'
        f'  </circle>\n'
        f'  <text x="{end_x - 10:.1f}" y="{end_y - 8:.1f}" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="{t["purple"]}">{m["total_contributions"]} total</text>\n'
    )

    # Language stacked bar + legend
    bar_x, bar_y, bar_w, bar_h = 36, 184, 928, 10
    langs = m["languages"]
    total_b = max(sum(sz for _, sz in langs), 1)
    lines.append(
        f'  <clipPath id="actLang_{theme_name}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>\n'
        f'  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t["track"]}"/>\n'
        f'  <g clip-path="url(#actLang_{theme_name})">\n'
    )
    cx = float(bar_x)
    pal = t["lang_palette"]
    for idx, (name, sz) in enumerate(langs):
        sw = (sz / total_b) * bar_w
        if idx == len(langs) - 1:
            sw = (bar_x + bar_w) - cx
        lines.append(f'    <rect x="{cx:.1f}" y="{bar_y}" width="{max(sw - 2, 2):.1f}" height="{bar_h}" fill="{pal[idx % len(pal)]}"/>\n')
        cx += sw
    lines.append("  </g>\n")

    step = bar_w / max(len(langs), 1)
    for idx, (name, sz) in enumerate(langs):
        pct = (sz / total_b) * 100
        lx = bar_x + idx * step
        col = pal[idx % len(pal)]
        lines.append(
            f'  <circle cx="{lx + 5:.1f}" cy="222" r="4.5" fill="{col}"/>\n'
            f'  <text x="{lx + 15:.1f}" y="226" class="mono" font-size="12" font-weight="600" fill="{t["text"]}">{escape(name)} {pct:.1f}%</text>\n'
        )

    lines.append("</svg>\n")
    return "".join(lines)


def build_snake_grid(m: dict, theme_name: str, t: dict) -> str:
    """Render real 52x7 GitHub contribution heatmap with animated Tokyo Night snake."""
    w, h = 1000, 165
    weeks = m["weeks"][-52:]
    cell = 13
    gap = 4.2
    grid_w = len(weeks) * (cell + gap) - gap
    start_x = (w - grid_w) / 2
    start_y = 44

    max_c = max((d["contributionCount"] for wk in weeks for d in wk["contributionDays"]), default=1)
    max_c = max(max_c, 1)

    lines = [
        svg_head(w, h),
        f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.3"/>\n',
        f'  <text x="36" y="28" class="mono" font-size="11.5" font-weight="700" fill="{t["muted"]}">CONTRIBUTION GRID // {m["total_contributions"]} CONTRIBUTIONS</text>\n',
        f'  <text x="{w - 36}" y="28" text-anchor="end" class="mono" font-size="11" fill="{t["sub"]}">LIVE CALENDAR</text>\n',
    ]

    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk["contributionDays"]):
            cnt = day["contributionCount"]
            if cnt == 0:
                lvl = 0
            elif cnt <= max(1, max_c * 0.25):
                lvl = 1
            elif cnt <= max(2, max_c * 0.5):
                lvl = 2
            elif cnt <= max(3, max_c * 0.75):
                lvl = 3
            else:
                lvl = 4
            cx = start_x + wi * (cell + gap)
            cy = start_y + di * (cell + gap)
            lines.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{t["grid_levels"][lvl]}"/>\n'
            )

    # Glowing 8-segment neon Tokyo Night snake with outer head aura
    path_pts = []
    for row in range(7):
        y = start_y + row * (cell + gap) + cell / 2
        x0 = start_x + cell / 2
        x1 = start_x + (len(weeks) - 1) * (cell + gap) + cell / 2
        if row % 2 == 0:
            path_pts.extend([f"{x0:.1f},{y:.1f}", f"{x1:.1f},{y:.1f}"])
        else:
            path_pts.extend([f"{x1:.1f},{y:.1f}", f"{x0:.1f},{y:.1f}"])
    snake_path = "M " + " L ".join(path_pts)

    # Soft outer glow halo around head
    lines.append(
        f'  <circle r="11" fill="{t["purple"]}" opacity="0.28">\n'
        f'    <animateMotion path="{snake_path}" dur="14s" begin="-4.8s" repeatCount="indefinite"/>\n'
        f'  </circle>\n'
    )
    for rad, col, op, begin_off in [
        (6.6, t["purple"], 1.0, "-4.80s"),
        (6.0, t["blue"], 0.95, "-4.91s"),
        (5.4, t["blue"], 0.88, "-5.02s"),
        (4.8, t["cyan"], 0.82, "-5.13s"),
        (4.3, t["cyan"], 0.74, "-5.24s"),
        (3.8, t["green"], 0.66, "-5.35s"),
        (3.2, t["green"], 0.55, "-5.46s"),
        (2.6, t["amber"], 0.45, "-5.57s"),
    ]:
        lines.append(
            f'  <circle r="{rad}" fill="{col}" opacity="{op}">\n'
            f'    <animateMotion path="{snake_path}" dur="14s" begin="{begin_off}" repeatCount="indefinite"/>\n'
            f'  </circle>\n'
        )

    lines.append("</svg>\n")
    return "".join(lines)


def main() -> None:
    raw = None
    if "--json" in sys.argv:
        idx = sys.argv.index("--json")
        raw = json.loads(Path(sys.argv[idx + 1]).read_text(encoding="utf-8-sig"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            raw = fetch_graphql(USERNAME, token)
        else:
            raise SystemExit("Provide GITHUB_TOKEN or --json <file>.")

    metrics = compute_metrics(raw)
    for theme_name, t in THEMES.items():
        (ASSETS / f"stats-{theme_name}.svg").write_text(build_stats_card(metrics, theme_name, t), encoding="utf-8")
        (ASSETS / f"streak-{theme_name}.svg").write_text(build_streak_card(metrics, theme_name, t), encoding="utf-8")
        (ASSETS / f"activity-{theme_name}.svg").write_text(build_activity_card(metrics, theme_name, t), encoding="utf-8")
        if "--skip-snake" not in sys.argv:
            (ASSETS / f"snake-{theme_name}.svg").write_text(build_snake_grid(metrics, theme_name, t), encoding="utf-8")

    print(
        f"Generated Tokyo Night telemetry: {metrics['total_contributions']} contribs, "
        f"{metrics['commits']} commits, streak={metrics['cur_streak']}d/{metrics['best_streak']}d."
    )


if __name__ == "__main__":
    main()
