"""Generate a private-aware, repository-anonymous GitHub activity SVG."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from typing import Any

GRAPHQL_URL = "https://api.github.com/graphql"
BG = "#000000"
BORDER = "#263241"
TEXT = "#E6EDF3"
MUTED = "#8392A5"
ACCENT = "#307ed7"
ACCENT_BRIGHT = "#BAE6FD"
LEVEL_COLORS = ["#171E27", "#183548", "#24536D", "#367FA0", "#7DD3FC"]

QUERY = """
query ContributionActivity($from: DateTime!, $to: DateTime!) {
  viewer {
    contributionsCollection(from: $from, to: $to) {
      hasAnyRestrictedContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_contributions(token: str, start: date, end: date) -> dict[str, Any]:
    payload = {
        "query": QUERY,
        "variables": {
            "from": f"{start.isoformat()}T00:00:00Z",
            "to": f"{end.isoformat()}T23:59:59Z",
        },
    }
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "baalint-877-activity-card",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"GitHub GraphQL request failed (HTTP {exc.code}): {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach GitHub GraphQL API: {exc.reason}") from exc

    if body.get("errors"):
        messages = "; ".join(str(item.get("message", "GraphQL error")) for item in body["errors"])
        raise RuntimeError(f"GitHub GraphQL returned an error: {messages}")
    try:
        return body["data"]["viewer"]["contributionsCollection"]
    except (KeyError, TypeError) as exc:
        raise RuntimeError("GitHub GraphQL response did not contain the contribution calendar.") from exc


def normalize_days(collection: dict[str, Any], start: date, end: date) -> dict[date, int]:
    counts: dict[date, int] = {}
    for week in collection["contributionCalendar"]["weeks"]:
        for item in week["contributionDays"]:
            day = date.fromisoformat(item["date"])
            if start <= day <= end:
                counts[day] = int(item["contributionCount"])
    current = start
    while current <= end:
        counts.setdefault(current, 0)
        current += timedelta(days=1)
    return counts


def calculate_metrics(days: dict[date, int], end: date) -> dict[str, Any]:
    ordered_dates = sorted(days)
    values = [days[day] for day in ordered_dates]

    longest = 0
    run = 0
    for value in values:
        if value > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    # A streak remains current through today even before today's contribution is made.
    index = len(ordered_dates) - 1
    if index >= 0 and ordered_dates[index] == end and days[end] == 0:
        index -= 1
    current = 0
    while index >= 0 and days[ordered_dates[index]] > 0:
        current += 1
        index -= 1

    busiest_date = max(ordered_dates, key=lambda day: (days[day], day)) if ordered_dates else None
    busiest_count = days[busiest_date] if busiest_date else 0
    return {
        "total": sum(values),
        "current_streak": current,
        "longest_streak": longest,
        "busiest_count": busiest_count,
        "busiest_date": busiest_date,
    }


def contribution_level(count: int, positive_counts: list[int]) -> int:
    if count <= 0 or not positive_counts:
        return 0
    ordered = sorted(positive_counts)
    q25 = ordered[int((len(ordered) - 1) * 0.25)]
    q50 = ordered[int((len(ordered) - 1) * 0.50)]
    q75 = ordered[int((len(ordered) - 1) * 0.75)]
    if q25 == q75:
        return 2
    if count >= q75:
        return 4
    if count >= q50:
        return 3
    if count >= q25:
        return 2
    return 1


FONT = "ui-monospace, SFMono-Regular, JetBrains Mono, Consolas, monospace"
SANS = "Inter, 'Segoe UI', system-ui, -apple-system, Helvetica, Arial, sans-serif"
VIOLET, CYAN, PINK = "#8B5CF6", "#22D3EE", "#F472B6"
CELL_LEVELS = ["#17142B", "#3B2A7A", "#6A3FD8", "#A25CF5", "#22D3EE"]


def render_svg(days: dict[date, int], start: date, end: date, metrics: dict[str, Any]) -> str:
    """Glass card with an animated aurora heatmap (cells ripple in, peaks pulse)."""
    width, height = 1000, 330
    pad_l, pad_r, grid_y = 70, 32, 112
    grid_start = start - timedelta(days=start.weekday())
    grid_end = end + timedelta(days=6 - end.weekday())
    week_count = ((grid_end - grid_start).days // 7) + 1
    pitch = (width - pad_l - pad_r) / week_count
    cell = round(pitch * 0.78, 2)
    positives = [v for v in days.values() if v > 0]

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">GitHub activity over the last 12 months</title>',
        '<desc id="desc">An anonymized contribution heatmap with aggregate totals and streak statistics. No repository names or contribution details are shown.</desc>',
        '<defs>',
        f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".7"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".7"/></linearGradient>',
        f'<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/><animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="8s" repeatCount="indefinite"/></linearGradient>',
        f'<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>',
        '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>',
        f'<clipPath id="card"><rect width="{width}" height="{height}" rx="20"/></clipPath>',
        '<style>',
        '.c{opacity:0;animation:pop .7s cubic-bezier(.2,.8,.2,1) forwards}',
        '@keyframes pop{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}',
        '.p{animation:pop .7s cubic-bezier(.2,.8,.2,1) forwards,glow 2.8s ease-in-out infinite}',
        '@keyframes glow{0%,100%{filter:brightness(1)}50%{filter:brightness(1.7)}}',
        '.c,.p{transform-box:fill-box;transform-origin:center}',
        '.st{opacity:0;animation:up .9s ease-out forwards}',
        '@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}',
        '</style>',
        '</defs>',
        '<g clip-path="url(#card)">',
        f'<rect width="{width}" height="{height}" fill="#07060F"/>',
        f'<g filter="url(#blur)"><circle cx="140" cy="40" r="110" fill="{VIOLET}" opacity=".30"><animateTransform attributeName="transform" type="translate" values="0 0;200 40;0 0" dur="18s" repeatCount="indefinite"/></circle>'
        f'<circle cx="880" cy="300" r="120" fill="{CYAN}" opacity=".22"><animateTransform attributeName="transform" type="translate" values="0 0;-220 -30;0 0" dur="15s" repeatCount="indefinite"/></circle></g>',
        '</g>',
        f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="20" fill="#fff" fill-opacity=".03" stroke="url(#edge)"/>',
        f'<text x="32" y="48" fill="#EDEBFF" font-family="{SANS}" font-size="20" font-weight="700">Activity</text>',
        f'<text x="112" y="48" fill="#8A87A8" font-family="{FONT}" font-size="12">last 12 months · public + private totals</text>',
        f'<rect x="32" y="66" width="{width-64}" height="1.5" fill="url(#bar)" opacity=".8"/>',
    ]

    seen: set[tuple[int, int]] = set()
    cur = start
    while cur <= end:
        if cur.day == 1 and (cur.year, cur.month) not in seen:
            seen.add((cur.year, cur.month))
            x = pad_l + ((cur - grid_start).days // 7) * pitch
            p.append(f'<text x="{x:.1f}" y="{grid_y - 14}" fill="#8A87A8" font-family="{FONT}" font-size="10">{escape(cur.strftime("%b").lower())}</text>')
        cur += timedelta(days=1)
    for label, row in (("mon", 0), ("wed", 2), ("fri", 4)):
        p.append(f'<text x="32" y="{grid_y + row * pitch + cell * 0.8:.1f}" fill="#8A87A8" font-family="{FONT}" font-size="10">{label}</text>')

    total_days = (grid_end - grid_start).days + 1
    for offset in range(total_days):
        day = grid_start + timedelta(days=offset)
        if day < start or day > end:
            continue
        col = offset // 7
        x = pad_l + col * pitch
        y = grid_y + day.weekday() * pitch
        count = days.get(day, 0)
        level = contribution_level(count, positives)
        delay = round(col * 0.035 + day.weekday() * 0.02, 3)
        klass = "p" if level == 4 else "c"
        tip = escape(f"{day.isoformat()}: {count} contributions")
        p.append(f'<rect class="{klass}" style="animation-delay:{delay}s" x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{CELL_LEVELS[level]}"><title>{tip}</title></rect>')

    # legend
    ly, lx = 54, width - 32
    p.append(f'<text x="{lx - 6 * 15 - 34}" y="{ly}" fill="#8A87A8" font-family="{FONT}" font-size="10">less</text>')
    for i, c in enumerate(CELL_LEVELS):
        p.append(f'<rect x="{lx - 6 * 15 - 4 + i * 15}" y="{ly - 9}" width="11" height="11" rx="3" fill="{c}"/>')
    p.append(f'<text x="{lx - 6 * 15 - 4 + 5 * 15 + 3}" y="{ly}" fill="#8A87A8" font-family="{FONT}" font-size="10">more</text>')

    busiest = metrics["busiest_date"].isoformat() if metrics["busiest_date"] else "n/a"
    items = [
        (f'{metrics["total"]:,}', "contributions"),
        (f'{metrics["current_streak"]}d', "current streak"),
        (f'{metrics["longest_streak"]}d', "longest streak"),
        (str(metrics["busiest_count"]), f"busiest day · {busiest}"),
    ]
    col_w = (width - 64) / 4
    for i, (value, label) in enumerate(items):
        x = 32 + i * col_w
        d = 1.2 + i * 0.15
        p.append(f'<g class="st" style="animation-delay:{d}s">')
        if i:
            p.append(f'<line x1="{x - 14:.1f}" y1="262" x2="{x - 14:.1f}" y2="304" stroke="#fff" stroke-opacity=".10"/>')
        p.append(f'<text x="{x:.1f}" y="288" fill="url(#ink)" font-family="{SANS}" font-size="32" font-weight="800">{escape(value)}</text>')
        p.append(f'<text x="{x:.1f}" y="307" fill="#8A87A8" font-family="{FONT}" font-size="11">{escape(label)}</text>')
        p.append('</g>')
    p.append("</svg>")
    return "\n".join(p)


def build_sample_data(end: date) -> dict[date, int]:
    start = end - timedelta(days=364)
    result: dict[date, int] = {}
    for offset in range(365):
        day = start + timedelta(days=offset)
        value = 0
        if day.weekday() not in (5, 6):
            seed = (offset * 17 + day.month * 11) % 13
            if seed > 2:
                value = (seed % 5) + (2 if day.weekday() in (1, 2, 3) else 0)
        if offset in (42, 178, 289):
            value = 14
        result[day] = value
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="assets/activity.svg", help="Output SVG path")
    parser.add_argument("--sample", action="store_true", help="Generate preview SVG using synthetic data")
    args = parser.parse_args()

    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=364)
    if args.sample:
        days = build_sample_data(end)
    else:
        token = os.environ.get("GH_CONTRIBUTIONS_TOKEN", "").strip()
        if not token:
            print("Missing GH_CONTRIBUTIONS_TOKEN environment variable.", file=sys.stderr)
            return 2
        try:
            collection = fetch_contributions(token, start, end)
            days = normalize_days(collection, start, end)
            if not collection.get("hasAnyRestrictedContributions"):
                print(
                    "Warning: no restricted contributions reported. Check the GitHub private-contribution setting and the token's read:user scope.",
                    file=sys.stderr,
                )
        except (RuntimeError, KeyError, ValueError) as exc:
            print(str(exc), file=sys.stderr)
            return 1

    metrics = calculate_metrics(days, end)
    svg = render_svg(days, start, end, metrics)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    print(
        f"Updated {output}: {metrics['total']:,} contributions, current streak {metrics['current_streak']}d, "
        f"longest streak {metrics['longest_streak']}d, busiest day {metrics['busiest_count']} ({metrics['busiest_date']})."
    )
    if args.sample:
        print("Sample preview only: all displayed contribution values are synthetic.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
