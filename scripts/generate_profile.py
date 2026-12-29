import base64
import hashlib
import html
import io
import math
import os
import re
import textwrap
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from PIL import Image

# --- Configuration ---
USERNAME = os.getenv("GITHUB_USERNAME", "Aritnatic")
DISPLAY_NAME = "Aritra Jana"
EDUCATION = "Final-year Diploma in CSE, C.V. Raman Polytechnic"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
PROJECTS_DIR = ASSETS_DIR / "projects"
README_PATH = ROOT_DIR / "README.md"

GRAPHQL_URL = "https://api.github.com/graphql"

# Official GitHub language colors (unlisted languages get a deterministic fallback)
LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "C": "#555555",
    "C++": "#F34B7D",
    "C#": "#178600",
    "Java": "#B07219",
    "PHP": "#4F5D95",
    "Shell": "#89E051",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Jupyter Notebook": "#DA5B0B",
    "Dart": "#00B4AB",
    "Kotlin": "#A97BFF",
    "Swift": "#F05138",
    "Ruby": "#701516",
    "Vue": "#41B883",
    "Svelte": "#FF3E00",
    "SCSS": "#C6538C",
    "Dockerfile": "#384D54",
    "Makefile": "#427819",
    "Assembly": "#6E4C13",
}

CONTRIB_COLORS = {
    "NONE": "#1c2330",
    "FIRST_QUARTILE": "#0e4429",
    "SECOND_QUARTILE": "#006d32",
    "THIRD_QUARTILE": "#26a641",
    "FOURTH_QUARTILE": "#39d353",
}

# 5x7 bitmap font (includes crisp slashed zero and terminal chevron)
PIXEL_FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00001", "00001", "00001", "00001", "10001", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

# Monochrome 24x24 vector icon path for Python
PYTHON_ICON_PATHS = (
    "M11.914 0C5.82 0 6.2 2.656 6.2 2.656l.007 2.752h5.814v.826H3.9S0 5.789 0 "
    "11.969c0 6.18 3.403 5.96 3.403 5.96h2.03v-2.867s-.109-3.42 3.35-3.42h5.766s"
    "3.24.052 3.24-3.148V3.202S18.28 0 11.913 0zM8.708 1.85c.578 0 1.046.47 "
    "1.046 1.052 0 .581-.468 1.051-1.046 1.051-.579 0-1.046-.47-1.046-1.051 "
    "0-.582.467-1.052 1.046-1.052z "
    "M12.087 24c6.092 0 5.712-2.656 5.712-2.656l-.007-2.752h-5.814v-.826h8.123S"
    "24 18.211 24 12.031c0-6.18-3.403-5.96-3.403-5.96h-2.03v2.867s.109 3.42-3.35 "
    "3.42H9.451s-3.24-.052-3.24 3.148v5.292S5.72 24 12.087 24zm3.206-1.85c-.578 "
    "0-1.046-.47-1.046-1.052 0-.581.468-1.051 1.046-1.051.579 0 1.046.47 "
    "1.046 1.051 0 .582-.467 1.052-1.046 1.052z"
)


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def truncate(text: str, limit: int) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.lower()).strip("-")
    return slug or "repo"


def language_color(lang_name: str, api_color: str | None = None) -> str:
    if api_color:
        return api_color
    if lang_name in LANG_COLORS:
        return LANG_COLORS[lang_name]
    digest = hashlib.md5(lang_name.encode("utf-8")).hexdigest()
    return f"#{digest[:6]}"


def darken_hex(hex_color: str, factor: float = 0.7) -> str:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return "#30363d"
    r = max(0, int(int(hex_color[0:2], 16) * factor))
    g = max(0, int(int(hex_color[2:4], 16) * factor))
    b = max(0, int(int(hex_color[4:6], 16) * factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def measure_pixel_text(text: str, pixel: float = 3.0, gap: float = 3.0) -> float:
    text = text.upper()
    glyphs = [PIXEL_FONT.get(ch, PIXEL_FONT[" "]) for ch in text]
    if not glyphs:
        return 0.0
    return sum(len(g[0]) * pixel for g in glyphs) + gap * (len(glyphs) - 1)


def render_pixel_text(
    text: str,
    x: float,
    y: float,
    pixel: float = 3.0,
    gap: float = 3.0,
    color: str = "#f0f6fc",
    align: str = "left",
) -> str:
    text = text.upper()
    glyphs = [PIXEL_FONT.get(ch, PIXEL_FONT[" "]) for ch in text]
    total_w = measure_pixel_text(text, pixel=pixel, gap=gap)
    if align == "center":
        cursor_x = x - total_w / 2.0
    elif align == "right":
        cursor_x = x - total_w
    else:
        cursor_x = x

    rects = []
    w_pad = pixel + 0.05
    for glyph in glyphs:
        for row_idx, row in enumerate(glyph):
            for col_idx, bit in enumerate(row):
                if bit == "1":
                    rx = cursor_x + col_idx * pixel
                    ry = y + row_idx * pixel
                    rects.append(
                        f'<rect x="{rx:.2f}" y="{ry:.2f}" width="{w_pad:.2f}" height="{w_pad:.2f}" fill="{color}"/>'
                    )
        cursor_x += len(glyph[0]) * pixel + gap
    return "".join(rects)


def render_star_outline(
    cx: float,
    cy: float,
    outer_r: float = 5.0,
    stroke: str = "#3fb950",
    stroke_width: float = 1.3,
) -> str:
    inner_r = outer_r * 0.44
    pts = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append(f"{cx + r * math.cos(angle):.2f},{cy + r * math.sin(angle):.2f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="none" stroke="{stroke}" '
        f'stroke-width="{stroke_width}" stroke-linejoin="round"/>'
    )


def render_language_icon(lang_name: str, color: str, right_x: float, center_y: float) -> str:
    label_w = len(lang_name) * 7.25
    icon_cx = right_x - label_w - 13
    if lang_name == "Python":
        return (
            f'<g transform="translate({icon_cx - 7:.2f}, {center_y - 7:.2f}) scale(0.58)">'
            f'<path d="{PYTHON_ICON_PATHS}" fill="{color}"/>'
            f'</g>'
        )
    return (
        f'<rect x="{icon_cx - 4.5:.2f}" y="{center_y - 4.5:.2f}" width="9" height="9" '
        f'rx="2" fill="{color}"/>'
    )


def fetch_github_data() -> dict:
    if not GITHUB_TOKEN:
        raise RuntimeError(
            "GITHUB_TOKEN environment variable is missing. "
            "Set GITHUB_TOKEN before running this script."
        )

    query = """
    query($login: String!) {
      user(login: $login) {
        name
        login
        bio
        avatarUrl(size: 256)
        followers {
          totalCount
        }
        pullRequests {
          totalCount
        }
        allPublicRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) {
          totalCount
        }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
        repositories(
          first: 100
          ownerAffiliations: OWNER
          privacy: PUBLIC
          isFork: false
          orderBy: { field: PUSHED_AT, direction: DESC }
        ) {
          nodes {
            name
            description
            url
            stargazerCount
            pushedAt
            primaryLanguage {
              name
              color
            }
            languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 8) {
                    nodes {
                      messageHeadline
                      committedDate
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
    """

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Content-Type": "application/json",
    }
    resp = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": {"login": USERNAME}},
        headers=headers,
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()
    if "errors" in payload:
        raise RuntimeError(f"GitHub GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def compute_streaks(weeks: list[dict]) -> tuple[int, int]:
    days = []
    for week in weeks:
        days.extend(week.get("contributionDays", []))
    days.sort(key=lambda d: d["date"])

    best = 0
    running = 0
    for day in days:
        if day["contributionCount"] > 0:
            running += 1
            best = max(best, running)
        else:
            running = 0

    current = 0
    if days:
        idx = len(days) - 1
        if days[idx]["contributionCount"] == 0 and idx > 0 and days[idx - 1]["contributionCount"] > 0:
            idx -= 1
        while idx >= 0 and days[idx]["contributionCount"] > 0:
            current += 1
            idx -= 1

    return current, best


def extract_metrics(user: dict) -> dict:
    all_repos = user["repositories"]["nodes"] or []
    project_repos = [
        r for r in all_repos if r["name"].lower() != USERNAME.lower()
    ]

    total_stars = sum(r.get("stargazerCount", 0) for r in all_repos)

    lang_bytes: dict[str, int] = {}
    lang_palette: dict[str, str] = {}
    for repo in project_repos:
        edges = (repo.get("languages") or {}).get("edges") or []
        for edge in edges:
            node = edge.get("node") or {}
            name = node.get("name")
            if not name:
                continue
            lang_bytes[name] = lang_bytes.get(name, 0) + edge.get("size", 0)
            lang_palette[name] = language_color(name, node.get("color"))

    sorted_languages = [
        (name, lang_palette[name])
        for name, _ in sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
    ]

    commits_list = []
    for repo in project_repos:
        branch_ref = repo.get("defaultBranchRef") or {}
        target = branch_ref.get("target") or {}
        history = (target.get("history") or {}).get("nodes") or []
        for commit in history:
            headline = (commit.get("messageHeadline") or "").strip()
            committed_date = commit.get("committedDate") or ""
            if headline:
                commits_list.append(
                    {
                        "repo": repo["name"],
                        "message": headline,
                        "date": committed_date,
                    }
                )
    commits_list.sort(key=lambda c: c["date"], reverse=True)
    latest_commits = commits_list[:10]

    sorted_projects = sorted(
        project_repos,
        key=lambda r: (r.get("stargazerCount", 0), r.get("pushedAt") or ""),
        reverse=True,
    )

    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]
    weeks = calendar.get("weeks", [])
    current_streak, best_streak = compute_streaks(weeks)

    total_commits = (
        contrib.get("totalCommitContributions", 0)
        + contrib.get("restrictedContributionsCount", 0)
    )

    return {
        "name": DISPLAY_NAME,
        "bio": (user.get("bio") or "").strip(),
        "avatar_url": user.get("avatarUrl") or "",
        "followers": user["followers"]["totalCount"],
        "public_repos": user["allPublicRepos"]["totalCount"],
        "total_stars": total_stars,
        "total_commits": total_commits,
        "total_prs": user["pullRequests"]["totalCount"],
        "yearly_contributions": calendar.get("totalContributions", 0),
        "current_streak": current_streak,
        "best_streak": best_streak,
        "weeks": weeks,
        "languages": sorted_languages,
        "latest_commits": latest_commits,
        "projects": sorted_projects,
        "latest_repo": project_repos[0]["name"] if project_repos else "",
        "top_language": sorted_languages[0][0] if sorted_languages else "Software",
    }


def fetch_pixel_avatar_data_uri(avatar_url: str) -> str:
    """Downloads the GitHub avatar, pixelates to 22x22, and integer-upscales 5x to 110x110."""
    try:
        resp = requests.get(avatar_url, timeout=20)
        resp.raise_for_status()
        img = Image.open(io.BytesIO(resp.content)).convert("RGB")
        side = min(img.size)
        left = (img.width - side) // 2
        top = (img.height - side) // 2
        img = img.crop((left, top, left + side, top + side))
        small = img.resize((22, 22), Image.Resampling.BILINEAR)
        pixelated = small.resize((110, 110), Image.Resampling.NEAREST)
        buf = io.BytesIO()
        pixelated.save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except Exception:
        return ""


def build_banner_svg(data: dict) -> str:
    raw_commits = data["latest_commits"]
    if not raw_commits:
        lines = ["Waiting for first public commit..."]
    else:
        lines = [
            truncate(f"{c['repo']}: {c['message']}", 32)
            for c in raw_commits
        ]
    while len(lines) < 6:
        lines = lines + lines
    lines = lines[:10]

    line_height = 11.0
    block_height = len(lines) * line_height
    duration = max(9.0, len(lines) * 2.1)

    commit_svg_lines = []
    for copy_idx in range(2):
        for i, text_line in enumerate(lines):
            y_pos = 117 + (copy_idx * block_height) + (i * line_height)
            commit_svg_lines.append(
                f'<text x="330" y="{y_pos:.1f}" class="term-line">{esc(text_line)}</text>'
            )

    languages = data["languages"][:18]
    if not languages:
        languages = [("Code", "#58a6ff")]

    books_svg = []
    shelf_configs = [
        {"y_base": 130, "x_start": 646, "max_x": 798},
        {"y_base": 188, "x_start": 646, "max_x": 798},
    ]
    shelf_idx = 0
    cursor_x = shelf_configs[0]["x_start"]

    for idx, (lang_name, color) in enumerate(languages):
        h_hash = int(hashlib.md5(lang_name.encode("utf-8")).hexdigest()[:4], 16)
        if idx == 0:
            bw = 22
            bh = 36
        else:
            bw = 9 + (h_hash % 5)
            bh = 25 + ((h_hash >> 3) % 10)

        if cursor_x + bw > shelf_configs[shelf_idx]["max_x"]:
            shelf_idx += 1
            if shelf_idx >= len(shelf_configs):
                break
            cursor_x = shelf_configs[shelf_idx]["x_start"]

        by = shelf_configs[shelf_idx]["y_base"] - bh
        spine_dark = darken_hex(color, 0.7)
        if idx == 0:
            detail = (
                f'<rect x="{cursor_x + 2}" y="{by + 4}" width="{bw - 4}" height="2" fill="{spine_dark}"/>'
                f'<rect x="{cursor_x + 2}" y="{by + 8}" width="{bw - 4}" height="1" fill="#f5ebd3" fill-opacity="0.45"/>'
                f'<rect x="{cursor_x + 2}" y="{by + bh - 6}" width="{bw - 4}" height="2" fill="{spine_dark}"/>'
            )
        else:
            detail = (
                f'<rect x="{cursor_x + 1}" y="{by + 4}" width="{bw - 2}" height="2" fill="{spine_dark}"/>'
                f'<rect x="{cursor_x + 1}" y="{by + bh - 5}" width="{bw - 2}" height="2" fill="{spine_dark}"/>'
            )

        books_svg.append(
            f'<g><title>{esc(lang_name)}</title>'
            f'<rect x="{cursor_x}" y="{by}" width="{bw}" height="{bh}" fill="{color}" stroke="#0a0d12" stroke-width="1"/>'
            f'{detail}</g>'
        )
        cursor_x += bw + 3

    ist_now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    hour_angle = math.radians(((ist_now.hour % 12) + ist_now.minute / 60.0) * 30 - 90)
    min_angle = math.radians(ist_now.minute * 6 - 90)
    cx, cy = 732, 56
    hx = cx + 10 * math.cos(hour_angle)
    hy = cy + 10 * math.sin(hour_angle)
    mx = cx + 15 * math.cos(min_angle)
    my = cy + 15 * math.sin(min_angle)

    name_w = measure_pixel_text(data["name"], pixel=3.5, gap=4.0)
    sign_w = max(256.0, min(420.0, name_w + 46.0))
    sign_x = 421.0 - sign_w / 2.0
    signboard_pixels = render_pixel_text(
        data["name"], x=421.0, y=41.5, pixel=3.5, gap=4.0, color="#141820", align="center"
    )

    cat_z_svg = render_pixel_text("Z", x=724, y=194, pixel=2.6, gap=0, color="#c9d1d9", align="left")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 320" width="840" height="320" role="img" aria-label="Pixel-art developer room for {esc(data['name'])}">
  <defs>
    <pattern id="wall-stripes" width="28" height="320" patternUnits="userSpaceOnUse">
      <rect width="14" height="320" fill="#171e2d"/>
      <rect x="14" width="14" height="320" fill="#1c2436"/>
    </pattern>
    <clipPath id="room-clip">
      <rect x="0" y="0" width="840" height="320" rx="14"/>
    </clipPath>
    <clipPath id="monitor-clip">
      <rect x="326" y="108" width="188" height="66"/>
    </clipPath>
    <style><![CDATA[
      .term-prompt {{
        font-family: 'Cascadia Code', 'Fira Code', 'Consolas', 'Courier New', monospace;
        font-size: 8.5px;
        fill: #a8b6c9;
      }}
      .term-line {{
        font-family: 'Cascadia Code', 'Fira Code', 'Consolas', 'Courier New', monospace;
        font-size: 8.2px;
        fill: #65df78;
      }}
      .commit-scroll {{
        animation: scrollCommits {duration:.1f}s linear infinite;
      }}
      @keyframes scrollCommits {{
        0% {{ transform: translateY(0px); }}
        100% {{ transform: translateY(-{block_height:.1f}px); }}
      }}
      .cloud-drift {{
        animation: driftCloud 12s ease-in-out infinite;
      }}
      @keyframes driftCloud {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(10px); }}
      }}
      .steam-1 {{ animation: riseSteam 2.4s ease-in-out infinite; }}
      .steam-2 {{ animation: riseSteam 2.4s ease-in-out 0.8s infinite; }}
      .steam-3 {{ animation: riseSteam 2.4s ease-in-out 1.6s infinite; }}
      @keyframes riseSteam {{
        0% {{ opacity: 0.2; transform: translateY(2px); }}
        45% {{ opacity: 0.85; }}
        100% {{ opacity: 0; transform: translateY(-6px); }}
      }}
      .zzz-float {{
        animation: floatZ 3.4s ease-in-out infinite;
      }}
      @keyframes floatZ {{
        0% {{ opacity: 0.15; transform: translate(0px, 6px); }}
        35% {{ opacity: 0.95; }}
        100% {{ opacity: 0; transform: translate(5px, -10px); }}
      }}
      .cat-tail {{
        transform-origin: 654px 241px;
        animation: wagTail 4.2s ease-in-out infinite;
      }}
      @keyframes wagTail {{
        0%, 100% {{ transform: rotate(0deg); }}
        50% {{ transform: rotate(5deg); }}
      }}
    ]]></style>
  </defs>

  <g clip-path="url(#room-clip)">
    <rect x="0" y="0" width="840" height="250" fill="url(#wall-stripes)"/>

    <rect x="0" y="250" width="840" height="70" fill="#3a271b"/>
    <rect x="0" y="248" width="840" height="6" fill="#5a3e28"/>
    <line x1="0" y1="270" x2="840" y2="270" stroke="#261910" stroke-width="2"/>
    <line x1="0" y1="286" x2="840" y2="286" stroke="#261910" stroke-width="2"/>
    <line x1="0" y1="302" x2="840" y2="302" stroke="#261910" stroke-width="2"/>
    <line x1="150" y1="254" x2="150" y2="270" stroke="#261910" stroke-width="2"/>
    <line x1="430" y1="254" x2="430" y2="270" stroke="#261910" stroke-width="2"/>
    <line x1="710" y1="254" x2="710" y2="270" stroke="#261910" stroke-width="2"/>
    <line x1="270" y1="270" x2="270" y2="286" stroke="#261910" stroke-width="2"/>
    <line x1="560" y1="270" x2="560" y2="286" stroke="#261910" stroke-width="2"/>
    <line x1="185" y1="286" x2="185" y2="302" stroke="#261910" stroke-width="2"/>
    <line x1="495" y1="286" x2="495" y2="302" stroke="#261910" stroke-width="2"/>

    <g id="window">
      <rect x="34" y="34" width="172" height="126" fill="#0a0d12"/>
      <rect x="42" y="42" width="74" height="51" fill="#73bdfa"/>
      <rect x="124" y="42" width="74" height="51" fill="#73bdfa"/>
      <rect x="42" y="101" width="74" height="51" fill="#73bdfa"/>
      <rect x="124" y="101" width="74" height="51" fill="#73bdfa"/>
      <g class="cloud-drift">
        <rect x="52" y="57" width="28" height="8" fill="#ffffff"/>
        <rect x="58" y="51" width="14" height="6" fill="#ffffff"/>
      </g>
      <rect x="152" y="52" width="24" height="24" fill="#f5c83b"/>
      <rect x="148" y="56" width="32" height="16" fill="#f5c83b"/>
      <rect x="156" y="48" width="16" height="32" fill="#f5c83b"/>
      <rect x="22" y="160" width="196" height="10" fill="#6e482b"/>
      <rect x="22" y="167" width="196" height="3" fill="#4d311c"/>
    </g>

    <g id="signboard">
      <rect x="{sign_x:.1f}" y="32" width="{sign_w:.1f}" height="44" fill="#f5ebd3" stroke="#0a0d12" stroke-width="4"/>
      {signboard_pixels}
    </g>

    <g id="clock">
      <circle cx="{cx}" cy="{cy}" r="25" fill="#0a0d12"/>
      <circle cx="{cx}" cy="{cy}" r="21" fill="#f5ebd3"/>
      <line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#141820" stroke-width="3" stroke-linecap="round"/>
      <line x1="{cx}" y1="{cy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#141820" stroke-width="2.5" stroke-linecap="round"/>
    </g>

    <g id="shelves">
      <rect x="638" y="130" width="166" height="9" fill="#6e482b"/>
      <rect x="638" y="136" width="166" height="3" fill="#4d311c"/>
      <rect x="638" y="188" width="166" height="9" fill="#6e482b"/>
      <rect x="638" y="194" width="166" height="3" fill="#4d311c"/>
      {"".join(books_svg)}
    </g>

    <g id="plant">
      <rect x="134" y="214" width="46" height="8" fill="#a85d3c"/>
      <rect x="140" y="222" width="34" height="28" fill="#8f4d30"/>
      <rect x="140" y="222" width="34" height="3" fill="#703820"/>
      <rect x="154" y="176" width="6" height="38" fill="#2ea043"/>
      <rect x="132" y="198" width="22" height="8" fill="#38b24f"/>
      <rect x="160" y="192" width="24" height="8" fill="#2ea043"/>
      <rect x="136" y="184" width="18" height="7" fill="#2ea043"/>
      <rect x="160" y="174" width="20" height="7" fill="#38b24f"/>
    </g>

    <g id="lamp">
      <polygon points="266,118 306,118 316,192 252,192" fill="#303744" fill-opacity="0.92"/>
      <rect x="266" y="104" width="40" height="14" fill="#e8c455" stroke="#0a0d12" stroke-width="2"/>
      <rect x="268" y="114" width="36" height="3" fill="#c9a43c"/>
    </g>

    <g id="monitor">
      <rect x="318" y="86" width="206" height="96" fill="#3a4354" stroke="#0a0d12" stroke-width="2"/>
      <rect x="324" y="92" width="194" height="84" fill="#0d1624"/>
      <text x="330" y="104" class="term-prompt">$ git log --oneline</text>
      <g clip-path="url(#monitor-clip)">
        <g class="commit-scroll">
          {"".join(commit_svg_lines)}
        </g>
      </g>
      <rect x="410" y="182" width="22" height="6" fill="#2c3442"/>
      <rect x="378" y="188" width="86" height="4" fill="#4b5669"/>
    </g>

    <g id="desk">
      <rect x="244" y="192" width="346" height="14" fill="#6e482b"/>
      <rect x="244" y="203" width="346" height="3" fill="#4d311c"/>
      <rect x="258" y="206" width="11" height="44" fill="#5a3b23"/>
      <rect x="565" y="206" width="11" height="44" fill="#5a3b23"/>
    </g>

    <g id="mug">
      <rect x="512" y="170" width="20" height="22" fill="#dfd9cc"/>
      <rect x="532" y="175" width="5" height="11" fill="none" stroke="#dfd9cc" stroke-width="3"/>
      <rect x="514" y="171" width="16" height="2" fill="#4d311c"/>
      <rect class="steam-1" x="516" y="159" width="2" height="8" fill="#9aa4b2"/>
      <rect class="steam-2" x="521" y="159" width="2" height="8" fill="#9aa4b2"/>
      <rect class="steam-3" x="526" y="159" width="2" height="8" fill="#9aa4b2"/>
    </g>

    <g id="chair">
      <rect x="462" y="170" width="10" height="40" fill="#3b4252"/>
      <rect x="408" y="210" width="64" height="8" fill="#3b4252"/>
      <rect x="435" y="218" width="10" height="36" fill="#303744"/>
    </g>

    <g id="cat">
      <rect class="cat-tail" x="634" y="238" width="20" height="6" fill="#d6893b"/>
      <rect x="654" y="232" width="52" height="18" fill="#e39d4e"/>
      <rect x="664" y="232" width="5" height="6" fill="#c47a30"/>
      <rect x="676" y="232" width="5" height="6" fill="#c47a30"/>
      <rect x="698" y="224" width="20" height="16" fill="#e39d4e"/>
      <rect x="698" y="218" width="6" height="6" fill="#e39d4e"/>
      <rect x="712" y="218" width="6" height="6" fill="#e39d4e"/>
      <g class="zzz-float">
        {cat_z_svg}
      </g>
    </g>
  </g>
</svg>
"""


def build_about_svg(data: dict) -> str:
    avatar_uri = fetch_pixel_avatar_data_uri(data["avatar_url"])
    if data["bio"]:
        secondary_line = truncate(data["bio"], 74)
    elif data["latest_repo"]:
        secondary_line = f"{data['top_language']} developer. Working on {data['latest_repo']} right now."
    else:
        secondary_line = f"{data['top_language']} developer exploring computer science and AI."

    if avatar_uri:
        avatar_block = (
            f'<image x="700" y="31" width="110" height="110" '
            f'href="{avatar_uri}" image-rendering="pixelated" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        avatar_block = '<rect x="700" y="31" width="110" height="110" fill="#1c2430"/>'

    followers_txt = f"{data['followers']} follower" if data["followers"] == 1 else f"{data['followers']} followers"
    repos_txt = f"{data['public_repos']} repository" if data["public_repos"] == 1 else f"{data['public_repos']} repositories"
    stars_txt = f"{data['total_stars']} star" if data["total_stars"] == 1 else f"{data['total_stars']} stars"

    meta_left = f"{followers_txt} · {repos_txt} ·"
    star_cx = 30 + len(meta_left) * 7.22 + 12

    kicker_svg = render_pixel_text("> ABOUT", x=30, y=26, pixel=2.0, gap=2.0, color="#3fb950", align="left")
    star_outline = render_star_outline(cx=star_cx, cy=144, outer_r=4.6, stroke="#8b949e", stroke_width=1.2)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 174" width="840" height="174" role="img" aria-label="About {esc(data['name'])}">
  <style><![CDATA[
    .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 28px; font-weight: 800; fill: #f0f6fc; }}
    .bio {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 14px; fill: #c9d1d9; }}
    .edu {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12.5px; fill: #8b949e; }}
    .meta {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 12px; fill: #8b949e; }}
  ]]></style>
  <rect x="1" y="1" width="838" height="172" rx="12" fill="#10151c" stroke="#242c38" stroke-width="1.5"/>

  <g>{kicker_svg}</g>
  <text x="30" y="72" class="title">{esc(data['name'])}</text>
  <text x="30" y="98" class="bio">{esc(secondary_line)}</text>
  <text x="30" y="120" class="edu">{esc(EDUCATION)}</text>

  <text x="30" y="148" class="meta">{esc(meta_left)}</text>
  {star_outline}
  <text x="{star_cx + 11:.1f}" y="148" class="meta">{esc(stars_txt)}</text>

  <rect x="694" y="25" width="122" height="122" fill="#f0f6fc"/>
  <rect x="697" y="28" width="116" height="116" fill="#0a0d12"/>
  {avatar_block}
</svg>
"""


def build_stats_svg(data: dict) -> str:
    items = [
        (str(data["total_commits"]), "COMMITS"),
        (str(data["total_prs"]), "PULL REQS"),
        (str(data["total_stars"]), "STARS"),
        (f"{data['best_streak']}D", "BEST STREAK"),
    ]
    xs = [30, 236, 442, 648]
    blocks = []
    for (val, label), x in zip(items, xs):
        blocks.append(render_pixel_text(val, x=x, y=22, pixel=4.0, gap=4.0, color="#f0f6fc", align="left"))
        blocks.append(render_pixel_text(label, x=x, y=64, pixel=1.8, gap=1.8, color="#8b949e", align="left"))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 98" width="840" height="98" role="img" aria-label="GitHub Stats">
  <rect x="1" y="1" width="838" height="96" rx="12" fill="#10151c" stroke="#242c38" stroke-width="1.5"/>
  <g>{"".join(blocks)}</g>
</svg>
"""


def build_projects_header_svg() -> str:
    heading = render_pixel_text("> PROJECTS", x=4, y=8, pixel=2.6, gap=2.6, color="#3fb950", align="left")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 34" width="840" height="34" role="img" aria-label="Projects section header">
  <g>{heading}</g>
  <line x1="166" y1="17" x2="836" y2="17" stroke="#242c38" stroke-width="1.5" stroke-dasharray="4 6"/>
</svg>
"""


def build_identicon_svg(repo_name: str, accent_color: str, x0: int = 18, y0: int = 21) -> str:
    """Symmetric 8x8 pixel-art identicon unique to each repository."""
    digest = hashlib.sha256(repo_name.encode("utf-8")).digest()
    bg_tint = darken_hex(accent_color, 0.32)
    cell = 9
    pad = 10
    pixels = [
        f'<rect x="{x0}" y="{y0}" width="92" height="92" rx="8" fill="{bg_tint}"/>'
    ]
    bit_idx = 0
    for row in range(8):
        for col in range(4):
            byte_val = digest[bit_idx // 8]
            active = ((byte_val >> (bit_idx % 8)) & 1) == 1
            bit_idx += 1
            if (row, col) in ((0, 0), (7, 0)):
                active = False
            if active:
                for mirror_col in (col, 7 - col):
                    px = x0 + pad + mirror_col * cell
                    py = y0 + pad + row * cell
                    pixels.append(
                        f'<rect x="{px}" y="{py}" width="{cell}" height="{cell}" fill="{accent_color}"/>'
                    )
    return "".join(pixels)


def build_project_card_svg(repo: dict) -> str:
    name = repo["name"]
    desc = (repo.get("description") or "No description provided.").strip()
    stars = repo.get("stargazerCount", 0)
    primary_lang = repo.get("primaryLanguage") or {}
    lang_name = primary_lang.get("name") or "Code"
    lang_color = language_color(lang_name, primary_lang.get("color"))

    wrapped = textwrap.wrap(desc, width=36)
    if len(wrapped) > 3:
        wrapped = wrapped[:3]
        wrapped[2] = truncate(wrapped[2], 33)

    desc_tspans = []
    for idx, line in enumerate(wrapped):
        desc_tspans.append(
            f'<text x="126" y="{58 + idx * 16}" class="proj-desc">{esc(line)}</text>'
        )

    identicon = build_identicon_svg(name, lang_color)
    star_outline = render_star_outline(cx=132, cy=112, outer_r=5.2, stroke="#3fb950", stroke_width=1.4)
    stars_pixel = render_pixel_text(str(stars), x=145, y=106, pixel=1.8, gap=1.8, color="#3fb950", align="left")

    lang_text_x = 390
    lang_icon = render_language_icon(lang_name, lang_color, right_x=lang_text_x, center_y=112)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 408 134" width="408" height="134" role="img" aria-label="Project {esc(name)}">
  <style><![CDATA[
    .proj-title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #f0f6fc; }}
    .proj-desc {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; fill: #8b949e; }}
    .proj-lang {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 12px; fill: #8b949e; }}
  ]]></style>
  <rect x="1" y="1" width="406" height="132" rx="10" fill="#10151c" stroke="#242c38" stroke-width="1.5"/>

  <g>{identicon}</g>

  <text x="126" y="38" class="proj-title">{esc(truncate(name, 26))}</text>
  {"".join(desc_tspans)}

  {star_outline}
  <g>{stars_pixel}</g>

  {lang_icon}
  <text x="{lang_text_x}" y="116" text-anchor="end" class="proj-lang">{esc(lang_name)}</text>
</svg>
"""


def build_activity_svg(data: dict) -> str:
    recent_weeks = data["weeks"][-26:]
    cells = []
    start_x = 30
    start_y = 64
    size = 14
    step = 17

    for col_idx, week in enumerate(recent_weeks):
        for row_idx, day in enumerate(week.get("contributionDays", [])):
            level = day.get("contributionLevel", "NONE")
            fill = CONTRIB_COLORS.get(level, "#1c2330")
            x = start_x + col_idx * step
            y = start_y + row_idx * step
            tip = f"{day['date']}: {day['contributionCount']} contributions"
            cells.append(
                f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill}">'
                f'<title>{esc(tip)}</title></rect>'
            )

    kicker_svg = render_pixel_text("> ACTIVITY", x=30, y=26, pixel=2.0, gap=2.0, color="#3fb950", align="left")
    cur_lbl = "1 day" if data["current_streak"] == 1 else f"{data['current_streak']} days"
    best_lbl = "1 day" if data["best_streak"] == 1 else f"{data['best_streak']} days"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 220" width="840" height="220" role="img" aria-label="GitHub Activity">
  <style><![CDATA[
    .act-lbl {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 10.5px; fill: #8b949e; letter-spacing: 1.4px; }}
    .act-val {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 20px; font-weight: 800; fill: #f0f6fc; }}
  ]]></style>
  <rect x="1" y="1" width="838" height="218" rx="12" fill="#10151c" stroke="#242c38" stroke-width="1.5"/>

  <g>{kicker_svg}</g>

  <g id="heatmap">
    {"".join(cells)}
  </g>

  <text x="532" y="72" class="act-lbl">CURRENT STREAK</text>
  <text x="532" y="95" class="act-val">{esc(cur_lbl)}</text>

  <text x="532" y="124" class="act-lbl">BEST STREAK</text>
  <text x="532" y="147" class="act-val">{esc(best_lbl)}</text>

  <text x="532" y="176" class="act-lbl">THIS YEAR</text>
  <text x="532" y="199" class="act-val">{data['yearly_contributions']}</text>
</svg>
"""


def update_readme_projects(projects: list[dict]) -> None:
    if not README_PATH.exists():
        return

    content = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- PROJECTS:START -->"
    end_marker = "<!-- PROJECTS:END -->"
    if start_marker not in content or end_marker not in content:
        return

    card_links = []
    for repo in projects:
        slug = slugify(repo["name"])
        url = repo["url"]
        name = esc(repo["name"])
        card_links.append(
            f'  <a href="{url}"><img src="./assets/projects/{slug}.svg" width="400" alt="{name}" /></a>'
        )

    replacement = f"{start_marker}\n" + "\n".join(card_links) + f"\n{end_marker}"
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        flags=re.DOTALL,
    )
    updated = pattern.sub(replacement, content)
    README_PATH.write_text(updated, encoding="utf-8")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

    user = fetch_github_data()
    data = extract_metrics(user)

    (ASSETS_DIR / "banner.svg").write_text(build_banner_svg(data), encoding="utf-8")
    (ASSETS_DIR / "about.svg").write_text(build_about_svg(data), encoding="utf-8")
    (ASSETS_DIR / "stats.svg").write_text(build_stats_svg(data), encoding="utf-8")
    (ASSETS_DIR / "projects-header.svg").write_text(build_projects_header_svg(), encoding="utf-8")
    (ASSETS_DIR / "activity.svg").write_text(build_activity_svg(data), encoding="utf-8")

    for old_file in PROJECTS_DIR.glob("*.svg"):
        old_file.unlink()

    for repo in data["projects"]:
        slug = slugify(repo["name"])
        (PROJECTS_DIR / f"{slug}.svg").write_text(
            build_project_card_svg(repo), encoding="utf-8"
        )

    update_readme_projects(data["projects"])
    print(f"Generated profile SVGs for {USERNAME} ({len(data['projects'])} projects).")


if __name__ == "__main__":
    main()
