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
}

CONTRIB_COLORS = {
    "NONE": "#1a2230",
    "FIRST_QUARTILE": "#0e4429",
    "SECOND_QUARTILE": "#006d32",
    "THIRD_QUARTILE": "#26a641",
    "FOURTH_QUARTILE": "#39d353",
}

# Crisp 5x7 bitmap font for signboard, section headers, and Zzz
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
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

PYTHON_ICON_PATH = (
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


def shade_hex(hex_color: str, factor: float) -> str:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return "#30363d"
    r = min(255, max(0, int(int(hex_color[0:2], 16) * factor)))
    g = min(255, max(0, int(int(hex_color[2:4], 16) * factor)))
    b = min(255, max(0, int(int(hex_color[4:6], 16) * factor)))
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
    w_pad = pixel + 0.06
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


def render_star(
    cx: float,
    cy: float,
    outer_r: float = 5.2,
    fill: str = "none",
    stroke: str = "#8b949e",
    stroke_width: float = 1.3,
) -> str:
    inner_r = outer_r * 0.44
    pts = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append(f"{cx + r * math.cos(angle):.2f},{cy + r * math.sin(angle):.2f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_width}" stroke-linejoin="round"/>'
    )


def render_flame_icon(x: float, y: float, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x:.1f}, {y:.1f}) scale({scale:.2f})">'
        f'<path d="M12 1C12 1 18 6.5 18 13a6 6 0 1 1-12 0c0-2.8 1.5-5.3 3-7.2-.2 1.8.8 3 1.7 3.2C10.2 6.2 11 3.3 12 1z" fill="#f97316"/>'
        f'<path d="M12 7.5c0 0 3.4 3 3.4 6.2a3.4 3.4 0 1 1-6.8 0c0-1.4.7-2.6 1.6-3.6 0 1 .6 1.6 1.1 1.7-.2-1.4.2-2.9.7-4.3z" fill="#facc15"/>'
        f'<path d="M12 12.2c0 0 1.6 1.4 1.6 2.9a1.6 1.6 0 1 1-3.2 0c0-.8.6-1.9 1.6-2.9z" fill="#fef08a"/>'
        f'</g>'
    )


def render_language_badge(lang_name: str, color: str, right_x: float, center_y: float) -> str:
    label_w = len(lang_name) * 7.1
    icon_x = right_x - label_w - 19
    if lang_name == "Python":
        return (
            f'<g transform="translate({icon_x:.1f}, {center_y - 7:.1f}) scale(0.58)">'
            f'<path d="{PYTHON_ICON_PATH}" fill="#4b8bbe"/>'
            f'</g>'
        )
    if lang_name in ("JavaScript", "TypeScript"):
        abbr = "JS" if lang_name == "JavaScript" else "TS"
        txt_col = "#141820" if lang_name == "JavaScript" else "#ffffff"
        return (
            f'<rect x="{icon_x:.1f}" y="{center_y - 6.5:.1f}" width="13" height="13" rx="2" fill="{color}"/>'
            f'<text x="{icon_x + 6.5:.1f}" y="{center_y + 3.2:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="7.5" font-weight="800" fill="{txt_col}">{abbr}</text>'
        )
    return (
        f'<rect x="{icon_x + 2:.1f}" y="{center_y - 4.5:.1f}" width="9" height="9" rx="2" fill="{color}"/>'
    )


def fetch_github_data() -> dict:
    if not GITHUB_TOKEN:
        raise RuntimeError(
            "GITHUB_TOKEN environment variable is missing. Set GITHUB_TOKEN before running."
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
        pinnedItems(first: 6, types: REPOSITORY) {
          nodes {
            ... on Repository {
              name
            }
          }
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
            isArchived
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
    # Show only the top 3 pinned repositories, ordered by highest stars then latest updated
    pinned_names = {
        n["name"].lower()
        for n in ((user.get("pinnedItems") or {}).get("nodes") or [])
        if n and n.get("name")
    }
    pinned_repos = [
        r for r in all_repos if r["name"].lower() in pinned_names
    ]
    sorted_projects = sorted(
        pinned_repos,
        key=lambda r: (
            r.get("stargazerCount", 0),
            r.get("pushedAt") or "",
        ),
        reverse=True,
    )[:3]

    # Include all public repos; show the profile repo itself only if it has a description
    project_repos = [
        r
        for r in all_repos
        if r["name"].lower() != USERNAME.lower() or (r.get("description") or "").strip()
    ]
    non_profile_repos = [
        r for r in all_repos if r["name"].lower() != USERNAME.lower()
    ]

    total_stars = sum(r.get("stargazerCount", 0) for r in all_repos)

    lang_bytes: dict[str, int] = {}
    lang_palette: dict[str, str] = {}
    for repo in (non_profile_repos or all_repos):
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
    for repo in (non_profile_repos or all_repos):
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

    # Pinned repos first, then highest stars, then most recently updated
    sorted_projects = sorted(
        project_repos,
        key=lambda r: (
            1 if r["name"].lower() in pinned_names else 0,
            r.get("stargazerCount", 0),
            r.get("pushedAt") or "",
        ),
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

    latest_active = non_profile_repos[0]["name"] if non_profile_repos else ""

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
        "latest_repo": latest_active,
        "top_language": sorted_languages[0][0] if sorted_languages else "Software",
    }


def fetch_pixel_avatar_data_uri(avatar_url: str) -> str:
    """Downloads your live GitHub avatar, pixelates to 22x22, and upscales crisply to 110x110."""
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


def build_social_button_svg(label: str, kind: str) -> str:
    if kind == "github":
        w = 96
        icon = (
            '<g transform="translate(12, 7.5) scale(0.68)">'
            '<path fill="#e6edf3" d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.44 9.8 8.21 11.39.6.11.82-.26.82-.58 '
            '0-.29-.01-1.05-.02-2.06-3.34.73-4.04-1.61-4.04-1.61-.55-1.39-1.33-1.76-1.33-1.76-1.09-.74.08-.73.08-.73 '
            '1.2.08 1.84 1.24 1.84 1.24 1.07 1.83 2.81 1.3 3.5.99.11-.78.42-1.3.76-1.6-2.67-.3-5.47-1.33-5.47-5.93 '
            '0-1.31.47-2.38 1.24-3.22-.12-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.29-1.55 '
            '3.3-1.23 3.3-1.23.66 1.66.24 2.88.12 3.18.77.84 1.24 1.91 1.24 3.22 0 4.61-2.81 5.63-5.48 5.92.43.37.81 '
            '1.1.81 2.22 0 1.6-.01 2.89-.01 3.29 0 .32.22.7.83.58C20.57 21.8 24 17.3 24 12c0-6.63-5.37-12-12-12z"/>'
            "</g>"
        )
        text_x = 36
    else:
        w = 104
        icon = (
            '<g transform="translate(12, 7.5)">'
            '<rect x="0" y="0" width="16" height="16" rx="3" fill="#c9d1d9"/>'
            '<rect x="3.2" y="6.3" width="2.1" height="6.5" fill="#121822"/>'
            '<circle cx="4.25" cy="4.1" r="1.25" fill="#121822"/>'
            '<path d="M7.3 6.3h2v.95c.38-.62 1.1-1.1 2.15-1.1 1.55 0 2.45 1.02 2.45 2.75v3.9h-2.15V9.35c0-.85-.38-1.4-1.12-1.4-.77 0-1.18.55-1.18 1.4v3.45H7.3V6.3z" fill="#121822"/>'
            "</g>"
        )
        text_x = 36

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 32" width="{w}" height="32" role="img" aria-label="{esc(label)}">
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="30.5" rx="7" fill="#131923" stroke="#2d3748" stroke-width="1.2"/>
  {icon}
  <text x="{text_x}" y="20.5" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="600" fill="#e6edf3">{esc(label)}</text>
</svg>
"""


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

    line_height = 11.5
    block_height = len(lines) * line_height
    duration = max(9.5, len(lines) * 2.1)

    commit_svg_lines = []
    for copy_idx in range(2):
        for i, text_line in enumerate(lines):
            y_pos = 120 + (copy_idx * block_height) + (i * line_height)
            dot_col = "#56d364" if i % 2 == 0 else "#f2cc60"
            commit_svg_lines.append(
                f'<rect x="331" y="{y_pos - 5.5:.1f}" width="3.2" height="3.2" fill="{dot_col}"/>'
                f'<text x="339" y="{y_pos:.1f}" class="term-line">{esc(text_line)}</text>'
            )

    # Dynamic language books across the two right-hand shelves
    languages = data["languages"][:18]
    if not languages:
        languages = [("Code", "#58a6ff")]

    books_svg = []
    shelf_configs = [
        {"y_base": 134, "x_start": 642, "max_x": 798},
        {"y_base": 192, "x_start": 642, "max_x": 798},
    ]
    shelf_idx = 0
    cursor_x = shelf_configs[0]["x_start"]

    for idx, (lang_name, color) in enumerate(languages):
        h_hash = int(hashlib.md5(lang_name.encode("utf-8")).hexdigest()[:4], 16)
        bw = 18 if idx == 0 else 10 + (h_hash % 5)
        bh = 36 if idx == 0 else 26 + ((h_hash >> 3) % 10)

        if cursor_x + bw > shelf_configs[shelf_idx]["max_x"]:
            shelf_idx += 1
            if shelf_idx >= len(shelf_configs):
                break
            cursor_x = shelf_configs[shelf_idx]["x_start"]

        by = shelf_configs[shelf_idx]["y_base"] - bh
        dark = shade_hex(color, 0.65)
        light = shade_hex(color, 1.25)

        # Give the last book on the first shelf a cozy slight lean if space allows
        lean = ""
        end_lean = ""
        if shelf_idx == 0 and idx == len(languages) - 1 and cursor_x + bw + 10 < shelf_configs[0]["max_x"]:
            lean = f'<g transform="rotate(-12 {cursor_x + bw} {by + bh}) translate(4, 0)">'
            end_lean = "</g>"

        books_svg.append(
            f"{lean}<g><title>{esc(lang_name)}</title>"
            f'<rect x="{cursor_x}" y="{by}" width="{bw}" height="{bh}" fill="{color}" stroke="#0b0f17" stroke-width="1.2"/>'
            f'<rect x="{cursor_x + 1}" y="{by + 1}" width="2" height="{bh - 2}" fill="{light}" fill-opacity="0.45"/>'
            f'<rect x="{cursor_x + 1}" y="{by + 5}" width="{bw - 2}" height="2" fill="{dark}"/>'
            f'<rect x="{cursor_x + 1}" y="{by + bh - 6}" width="{bw - 2}" height="2" fill="{dark}"/>'
            f"</g>{end_lean}"
        )
        cursor_x += bw + 3

    # Wall clock set to current IST time
    ist_now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    hour_angle = math.radians(((ist_now.hour % 12) + ist_now.minute / 60.0) * 30 - 90)
    min_angle = math.radians(ist_now.minute * 6 - 90)
    cx, cy = 736, 56
    hx = cx + 10 * math.cos(hour_angle)
    hy = cy + 10 * math.sin(hour_angle)
    mx = cx + 15 * math.cos(min_angle)
    my = cy + 15 * math.sin(min_angle)

    # Framed signboard sized around name
    name_w = measure_pixel_text(data["name"], pixel=3.4, gap=3.8)
    sign_w = max(260.0, min(410.0, name_w + 54.0))
    sign_x = 421.0 - sign_w / 2.0
    signboard_pixels = render_pixel_text(
        data["name"], x=421.0, y=40.0, pixel=3.4, gap=3.8, color="#191614", align="center"
    )

    z_big = render_pixel_text("Z", x=748, y=200, pixel=2.2, gap=0, color="#c9d1d9", align="left")
    z_small = render_pixel_text("Z", x=734, y=220, pixel=1.6, gap=0, color="#8b949e", align="left")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 320" width="840" height="320" role="img" aria-label="Pixel-art developer room for {esc(data['name'])}">
  <defs>
    <pattern id="wall-stripes" width="28" height="320" patternUnits="userSpaceOnUse">
      <rect width="14" height="320" fill="#182235"/>
      <rect x="14" width="14" height="320" fill="#1e2a40"/>
    </pattern>
    <linearGradient id="sky-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#62a8e5"/>
      <stop offset="100%" stop-color="#9ad0f8"/>
    </linearGradient>
    <radialGradient id="sun-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff4b8" stop-opacity="0.9"/>
      <stop offset="60%" stop-color="#f7c948" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#f7c948" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="lamp-glow" cx="50%" cy="22%" r="65%">
      <stop offset="0%" stop-color="#ffd97d" stop-opacity="0.52"/>
      <stop offset="45%" stop-color="#f4b942" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#f4b942" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="floor-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4e3422"/>
      <stop offset="100%" stop-color="#352216"/>
    </linearGradient>
    <clipPath id="room-clip">
      <rect x="0" y="0" width="840" height="320" rx="14"/>
    </clipPath>
    <clipPath id="monitor-clip">
      <rect x="328" y="110" width="184" height="64"/>
    </clipPath>
    <style><![CDATA[
      .term-prompt {{
        font-family: 'Cascadia Code', 'Fira Code', 'Consolas', 'Courier New', monospace;
        font-size: 8.2px;
        fill: #8bd5ca;
      }}
      .term-line {{
        font-family: 'Cascadia Code', 'Fira Code', 'Consolas', 'Courier New', monospace;
        font-size: 7.9px;
        fill: #7ee787;
      }}
      .commit-scroll {{
        animation: scrollCommits {duration:.1f}s linear infinite;
      }}
      @keyframes scrollCommits {{
        0% {{ transform: translateY(0px); }}
        100% {{ transform: translateY(-{block_height:.1f}px); }}
      }}
      .cursor-blink {{
        animation: blinkCur 1.1s step-end infinite;
      }}
      @keyframes blinkCur {{
        0%, 50% {{ opacity: 1; }}
        51%, 100% {{ opacity: 0; }}
      }}
      .cloud-drift {{
        animation: driftCloud 14s ease-in-out infinite;
      }}
      @keyframes driftCloud {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(9px); }}
      }}
      .steam-1 {{ animation: riseSteam 2.5s ease-in-out infinite; }}
      .steam-2 {{ animation: riseSteam 2.5s ease-in-out 0.8s infinite; }}
      .steam-3 {{ animation: riseSteam 2.5s ease-in-out 1.6s infinite; }}
      @keyframes riseSteam {{
        0% {{ opacity: 0.15; transform: translateY(2px); }}
        45% {{ opacity: 0.75; }}
        100% {{ opacity: 0; transform: translateY(-7px); }}
      }}
      .zzz-1 {{ animation: floatZ 3.4s ease-in-out infinite; }}
      .zzz-2 {{ animation: floatZ 3.4s ease-in-out 1.4s infinite; }}
      @keyframes floatZ {{
        0% {{ opacity: 0.1; transform: translate(0px, 6px); }}
        35% {{ opacity: 0.95; }}
        100% {{ opacity: 0; transform: translate(5px, -11px); }}
      }}
      .cat-tail {{
        transform-origin: 658px 258px;
        animation: wagTail 4.4s ease-in-out infinite;
      }}
      @keyframes wagTail {{
        0%, 100% {{ transform: rotate(0deg); }}
        50% {{ transform: rotate(6deg); }}
      }}
    ]]></style>
  </defs>

  <g clip-path="url(#room-clip)">
    <!-- Striped Wallpaper -->
    <rect x="0" y="0" width="840" height="252" fill="url(#wall-stripes)"/>
    <!-- Subtle vignette shading along top & edges -->
    <rect x="0" y="0" width="840" height="18" fill="#0b101b" fill-opacity="0.32"/>

    <!-- Wooden Floorboards & Baseboard -->
    <rect x="0" y="252" width="840" height="68" fill="url(#floor-grad)"/>
    <rect x="0" y="246" width="840" height="7" fill="#68462c"/>
    <rect x="0" y="245" width="840" height="2" fill="#825a3c"/>
    <rect x="0" y="253" width="840" height="2" fill="#291a10"/>
    <line x1="0" y1="270" x2="840" y2="270" stroke="#281a10" stroke-width="2"/>
    <line x1="0" y1="288" x2="840" y2="288" stroke="#281a10" stroke-width="2"/>
    <line x1="0" y1="306" x2="840" y2="306" stroke="#281a10" stroke-width="2"/>
    <line x1="120" y1="254" x2="120" y2="270" stroke="#281a10" stroke-width="2"/>
    <line x1="360" y1="254" x2="360" y2="270" stroke="#281a10" stroke-width="2"/>
    <line x1="610" y1="254" x2="610" y2="270" stroke="#281a10" stroke-width="2"/>
    <line x1="230" y1="270" x2="230" y2="288" stroke="#281a10" stroke-width="2"/>
    <line x1="510" y1="270" x2="510" y2="288" stroke="#281a10" stroke-width="2"/>
    <line x1="740" y1="270" x2="740" y2="288" stroke="#281a10" stroke-width="2"/>
    <line x1="160" y1="288" x2="160" y2="306" stroke="#281a10" stroke-width="2"/>
    <line x1="440" y1="288" x2="440" y2="306" stroke="#281a10" stroke-width="2"/>
    <line x1="690" y1="288" x2="690" y2="306" stroke="#281a10" stroke-width="2"/>

    <!-- Window (Left) -->
    <g id="window">
      <rect x="28" y="34" width="178" height="130" fill="#704c30" stroke="#0d1117" stroke-width="3"/>
      <rect x="36" y="42" width="162" height="114" fill="#18202c"/>
      <rect x="40" y="46" width="74" height="50" fill="url(#sky-grad)"/>
      <rect x="120" y="46" width="74" height="50" fill="url(#sky-grad)"/>
      <rect x="40" y="102" width="74" height="50" fill="url(#sky-grad)"/>
      <rect x="120" y="102" width="74" height="50" fill="url(#sky-grad)"/>
      <!-- Glowing pixel sun -->
      <circle cx="164" cy="68" r="26" fill="url(#sun-glow)"/>
      <rect x="154" y="58" width="20" height="20" fill="#f7cf4d"/>
      <rect x="150" y="62" width="28" height="12" fill="#f7cf4d"/>
      <rect x="158" y="54" width="12" height="28" fill="#f7cf4d"/>
      <rect x="156" y="60" width="16" height="16" fill="#ffea94"/>
      <!-- Soft pixel clouds -->
      <g class="cloud-drift">
        <rect x="48" y="64" width="32" height="8" fill="#ffffff"/>
        <rect x="54" y="58" width="18" height="6" fill="#ffffff"/>
        <rect x="48" y="70" width="32" height="3" fill="#dceefb"/>
        <rect x="54" y="122" width="24" height="7" fill="#ffffff" fill-opacity="0.9"/>
        <rect x="60" y="117" width="12" height="5" fill="#ffffff" fill-opacity="0.9"/>
      </g>
      <!-- Wooden windowsill -->
      <rect x="18" y="164" width="198" height="11" fill="#825737" stroke="#0d1117" stroke-width="2"/>
      <rect x="20" y="166" width="194" height="3" fill="#9c6c46"/>
    </g>

    <!-- Wooden Framed Signboard (Top-Center) -->
    <g id="signboard">
      <rect x="{sign_x - 8:.1f}" y="26" width="{sign_w + 16:.1f}" height="52" rx="3" fill="#7c5233" stroke="#0d1117" stroke-width="3"/>
      <rect x="{sign_x:.1f}" y="33" width="{sign_w:.1f}" height="38" fill="#f5e9cf" stroke="#2c1c10" stroke-width="2"/>
      <rect x="{sign_x + 2:.1f}" y="35" width="{sign_w - 4:.1f}" height="3" fill="#e7d5b1"/>
      <!-- Corner pegs -->
      <rect x="{sign_x - 5:.1f}" y="29" width="4" height="4" fill="#c79b68"/>
      <rect x="{sign_x + sign_w + 1:.1f}" y="29" width="4" height="4" fill="#c79b68"/>
      <rect x="{sign_x - 5:.1f}" y="71" width="4" height="4" fill="#c79b68"/>
      <rect x="{sign_x + sign_w + 1:.1f}" y="71" width="4" height="4" fill="#c79b68"/>
      {signboard_pixels}
    </g>

    <!-- Wall Clock (Top-Right) -->
    <g id="clock">
      <circle cx="{cx}" cy="{cy}" r="26" fill="#0d1117"/>
      <circle cx="{cx}" cy="{cy}" r="23" fill="#5e6a7d"/>
      <circle cx="{cx}" cy="{cy}" r="20" fill="#f5e9cf"/>
      <rect x="{cx - 1}" y="{cy - 17}" width="2" height="3" fill="#4a5568"/>
      <rect x="{cx - 1}" y="{cy + 14}" width="2" height="3" fill="#4a5568"/>
      <rect x="{cx - 17}" y="{cy - 1}" width="3" height="2" fill="#4a5568"/>
      <rect x="{cx + 14}" y="{cy - 1}" width="3" height="2" fill="#4a5568"/>
      <line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#1a202c" stroke-width="3" stroke-linecap="round"/>
      <line x1="{cx}" y1="{cy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#1a202c" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="{cx}" cy="{cy}" r="2.2" fill="#1a202c"/>
    </g>

    <!-- Bookshelves & Dynamic Language Books -->
    <g id="shelves">
      <rect x="634" y="134" width="172" height="10" fill="#7c5233" stroke="#0d1117" stroke-width="2"/>
      <rect x="636" y="136" width="168" height="2.5" fill="#9c6c46"/>
      <rect x="634" y="144" width="172" height="4" fill="#0b101b" fill-opacity="0.35"/>

      <rect x="634" y="192" width="172" height="10" fill="#7c5233" stroke="#0d1117" stroke-width="2"/>
      <rect x="636" y="194" width="168" height="2.5" fill="#9c6c46"/>
      <rect x="634" y="202" width="172" height="4" fill="#0b101b" fill-opacity="0.35"/>
      {"".join(books_svg)}
    </g>

    <!-- Ambient Warm Lamp Glow -->
    <ellipse cx="282" cy="148" rx="95" ry="74" fill="url(#lamp-glow)"/>

    <!-- Floor Shadows -->
    <ellipse cx="154" cy="268" rx="30" ry="6" fill="#1c110a" fill-opacity="0.55"/>
    <ellipse cx="418" cy="272" rx="180" ry="9" fill="#1c110a" fill-opacity="0.45"/>
    <ellipse cx="684" cy="269" rx="44" ry="6" fill="#1c110a" fill-opacity="0.55"/>

    <!-- Bushy Potted Plant (Left) -->
    <g id="plant">
      <rect x="130" y="228" width="48" height="9" fill="#b8623d" stroke="#0d1117" stroke-width="2"/>
      <rect x="136" y="237" width="36" height="30" fill="#9c4f2e" stroke="#0d1117" stroke-width="2"/>
      <rect x="138" y="239" width="8" height="26" fill="#b8623d" fill-opacity="0.45"/>
      <!-- Stems & Layered Pixel Leaves -->
      <rect x="151" y="182" width="5" height="46" fill="#237a36"/>
      <rect x="142" y="202" width="5" height="26" fill="#237a36"/>
      <rect x="160" y="198" width="5" height="30" fill="#237a36"/>
      <rect x="122" y="196" width="22" height="12" rx="2" fill="#2ea043"/>
      <rect x="126" y="192" width="14" height="6" fill="#3fb950"/>
      <rect x="162" y="190" width="24" height="12" rx="2" fill="#2ea043"/>
      <rect x="166" y="186" width="16" height="6" fill="#3fb950"/>
      <rect x="128" y="176" width="22" height="11" rx="2" fill="#3fb950"/>
      <rect x="154" y="172" width="24" height="12" rx="2" fill="#2ea043"/>
      <rect x="142" y="166" width="18" height="10" rx="2" fill="#4ac26b"/>
    </g>

    <!-- Desk Lamp (Left side of desk) -->
    <g id="lamp">
      <polygon points="274,126 290,126 312,192 252,192" fill="#ffd97d" fill-opacity="0.13"/>
      <rect x="279" y="124" width="6" height="64" fill="#636e7b" stroke="#0d1117" stroke-width="1.5"/>
      <rect x="267" y="185" width="30" height="7" fill="#4b5563" stroke="#0d1117" stroke-width="1.5"/>
      <polygon points="268,100 296,100 304,124 260,124" fill="#f7d560" stroke="#0d1117" stroke-width="2"/>
      <polygon points="272,103 292,103 297,121 267,121" fill="#ffeb99" fill-opacity="0.65"/>
    </g>

    <!-- Monitor & Scrolling Commits -->
    <g id="monitor">
      <rect x="316" y="88" width="208" height="96" rx="3" fill="#3c4657" stroke="#0d1117" stroke-width="2.5"/>
      <rect x="322" y="94" width="196" height="84" fill="#0d1520"/>
      <!-- Tiny status LED -->
      <rect x="506" y="98" width="4" height="4" fill="#3fb950"/>
      <text x="330" y="106" class="term-prompt">$ git log --oneline</text>
      <g clip-path="url(#monitor-clip)">
        <g class="commit-scroll">
          {"".join(commit_svg_lines)}
        </g>
      </g>
      <rect class="cursor-blink" x="331" y="170" width="5" height="2.5" fill="#3fb950"/>
      <!-- Monitor stand -->
      <rect x="410" y="184" width="20" height="6" fill="#2d3545" stroke="#0d1117" stroke-width="1.5"/>
      <rect x="382" y="188" width="76" height="5" fill="#4e596b" stroke="#0d1117" stroke-width="1.5"/>
    </g>

    <!-- Chunky Wooden Desk -->
    <g id="desk">
      <rect x="236" y="192" width="356" height="14" fill="#7c5233" stroke="#0d1117" stroke-width="2"/>
      <rect x="238" y="194" width="352" height="3" fill="#9c6c46"/>
      <rect x="250" y="206" width="13" height="62" fill="#633f25" stroke="#0d1117" stroke-width="2"/>
      <rect x="565" y="206" width="13" height="62" fill="#633f25" stroke="#0d1117" stroke-width="2"/>
      <rect x="263" y="206" width="302" height="5" fill="#2a1b10" fill-opacity="0.55"/>
    </g>

    <!-- Coffee Mug with Animated Steam -->
    <g id="mug">
      <rect x="518" y="170" width="22" height="22" rx="1" fill="#e9e2d0" stroke="#0d1117" stroke-width="2"/>
      <rect x="520" y="178" width="18" height="5" fill="#9c6c46"/>
      <rect x="540" y="175" width="6" height="11" rx="2" fill="none" stroke="#e9e2d0" stroke-width="3"/>
      <rect class="steam-1" x="523" y="158" width="2" height="8" fill="#cbd5e1"/>
      <rect class="steam-2" x="528" y="156" width="2" height="9" fill="#cbd5e1"/>
      <rect class="steam-3" x="533" y="158" width="2" height="8" fill="#cbd5e1"/>
    </g>

    <!-- Detailed Swivel Office Chair -->
    <g id="chair">
      <!-- Backrest -->
      <rect x="436" y="166" width="44" height="54" rx="6" fill="#3a4454" stroke="#0d1117" stroke-width="2"/>
      <rect x="442" y="172" width="32" height="42" rx="3" fill="#4a5568"/>
      <!-- Seat & Armrest -->
      <rect x="394" y="218" width="76" height="11" rx="3" fill="#323b4a" stroke="#0d1117" stroke-width="2"/>
      <rect x="406" y="204" width="26" height="5" rx="2" fill="#4a5568" stroke="#0d1117" stroke-width="1.5"/>
      <rect x="415" y="209" width="5" height="9" fill="#2d3545"/>
      <!-- Stem & Wheeled Base -->
      <rect x="428" y="229" width="8" height="28" fill="#2a3140" stroke="#0d1117" stroke-width="1.5"/>
      <polygon points="432,253 402,265 402,270 462,270 462,265" fill="#3a4454" stroke="#0d1117" stroke-width="1.5"/>
      <circle cx="405" cy="272" r="4" fill="#1a202c"/>
      <circle cx="432" cy="273" r="4" fill="#1a202c"/>
      <circle cx="459" cy="272" r="4" fill="#1a202c"/>
    </g>

    <!-- Sleeping Curled Orange Tabby Cat -->
    <g id="cat">
      <!-- Tail -->
      <rect class="cat-tail" x="634" y="254" width="24" height="7" rx="3" fill="#df8b3c" stroke="#0d1117" stroke-width="1.5"/>
      <!-- Body -->
      <rect x="652" y="242" width="56" height="24" rx="8" fill="#ec9f4c" stroke="#0d1117" stroke-width="2"/>
      <!-- Tabby stripes -->
      <rect x="668" y="244" width="5" height="9" fill="#c67028"/>
      <rect x="679" y="244" width="5" height="10" fill="#c67028"/>
      <rect x="690" y="244" width="5" height="8" fill="#c67028"/>
      <!-- Cream belly & paws -->
      <rect x="658" y="258" width="22" height="6" rx="2" fill="#f9d8a7"/>
      <rect x="698" y="258" width="12" height="6" rx="2" fill="#f9d8a7" stroke="#0d1117" stroke-width="1.2"/>
      <!-- Head & Ears -->
      <rect x="646" y="236" width="28" height="24" rx="6" fill="#ec9f4c" stroke="#0d1117" stroke-width="2"/>
      <polygon points="648,238 652,226 659,238" fill="#ec9f4c" stroke="#0d1117" stroke-width="1.8"/>
      <polygon points="661,238 668,226 672,238" fill="#ec9f4c" stroke="#0d1117" stroke-width="1.8"/>
      <polygon points="651,237 653,231 656,237" fill="#f7b29e"/>
      <polygon points="664,237 667,231 669,237" fill="#f7b29e"/>
      <!-- Closed sleeping eyes & nose -->
      <rect x="651" y="248" width="5" height="2" fill="#3a2112"/>
      <rect x="663" y="248" width="5" height="2" fill="#3a2112"/>
      <rect x="658" y="251" width="3" height="2" fill="#f28b82"/>
      <!-- Floating Zzz -->
      <g class="zzz-1">{z_big}</g>
      <g class="zzz-2">{z_small}</g>
    </g>
  </g>
</svg>
"""


def build_about_svg(data: dict) -> str:
    avatar_uri = fetch_pixel_avatar_data_uri(data["avatar_url"])
    if data["bio"]:
        secondary_line = truncate(data["bio"], 72)
    elif data["latest_repo"]:
        secondary_line = f"{data['top_language']} developer. Working on {data['latest_repo']} right now."
    else:
        secondary_line = f"{data['top_language']} developer exploring computer science and AI."

    if avatar_uri:
        avatar_block = (
            f'<image x="702" y="56" width="106" height="106" '
            f'href="{avatar_uri}" image-rendering="pixelated" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        avatar_block = '<rect x="702" y="56" width="106" height="106" fill="#1c2430"/>'

    followers_txt = f"{data['followers']} follower" if data["followers"] == 1 else f"{data['followers']} followers"
    repos_txt = f"{data['public_repos']} repository" if data["public_repos"] == 1 else f"{data['public_repos']} repositories"
    stars_txt = f"{data['total_stars']} star" if data["total_stars"] == 1 else f"{data['total_stars']} stars"

    # Build 3 neatly spaced metadata pills dynamically
    pills = [
        ("followers", followers_txt),
        ("repos", repos_txt),
        ("stars", stars_txt),
    ]
    pill_svg = []
    px = 28.0
    py = 140.0
    for kind, txt in pills:
        pw = max(84.0, len(txt) * 6.9 + 36.0)
        if kind == "followers":
            icon = (
                f'<g transform="translate({px + 10:.1f}, {py + 6.5:.1f})">'
                '<circle cx="5.5" cy="4" r="2.5" fill="none" stroke="#8b949e" stroke-width="1.3"/>'
                '<path d="M1.2 11.5c.4-2.3 2-3.5 4.3-3.5s3.9 1.2 4.3 3.5" fill="none" stroke="#8b949e" stroke-width="1.3" stroke-linecap="round"/>'
                '<circle cx="10.8" cy="4.8" r="1.8" fill="none" stroke="#8b949e" stroke-width="1.1"/>'
                "</g>"
            )
        elif kind == "repos":
            icon = (
                f'<g transform="translate({px + 10:.1f}, {py + 6.5:.1f})">'
                '<rect x="1.5" y="2" width="10" height="9" rx="1.5" fill="#b07a49" stroke="#e3b382" stroke-width="0.9"/>'
                '<line x1="1.5" y1="5.2" x2="11.5" y2="5.2" stroke="#5c3b1e" stroke-width="1.1"/>'
                "</g>"
            )
        else:
            icon = render_star(cx=px + 16.0, cy=py + 13.0, outer_r=5.2, fill="#f2cc60", stroke="#f2cc60", stroke_width=0.6)

        pill_svg.append(
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="26" rx="6" fill="#161d27" stroke="#293445" stroke-width="1"/>'
            f"{icon}"
            f'<text x="{px + 28:.1f}" y="{py + 17:.1f}" class="pill-txt">{esc(txt)}</text>'
        )
        px += pw + 10.0

    kicker_svg = render_pixel_text("> ABOUT", x=28, y=24, pixel=2.0, gap=2.0, color="#3fb950", align="left")

    # Crisp vector graduation cap for education line
    grad_cap = (
        '<g transform="translate(28, 110)">'
        '<polygon points="8,1 16,5 8,9 0,5" fill="#9aa4b2"/>'
        '<path d="M3 6.8v3.2c0 1.3 2.2 2.2 5 2.2s5-.9 5-2.2V6.8" fill="none" stroke="#9aa4b2" stroke-width="1.2"/>'
        '<line x1="15" y1="5.2" x2="15" y2="10.5" stroke="#d29922" stroke-width="1.2"/>'
        "</g>"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 186" width="840" height="186" role="img" aria-label="About {esc(data['name'])}">
  <defs>
    <filter id="green-glow" x="-4%" y="-10%" width="108%" height="120%">
      <feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="#2ea043" flood-opacity="0.32"/>
    </filter>
    <style><![CDATA[
      .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 28px; font-weight: 800; fill: #f0f6fc; }}
      .bio {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 14px; fill: #c9d1d9; }}
      .edu {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12.5px; fill: #8b949e; }}
      .pill-txt {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; font-weight: 500; fill: #c9d1d9; }}
      .active-txt {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 10.5px; font-weight: 700; fill: #56d364; letter-spacing: 0.6px; }}
      .pulse-dot {{ animation: pulseDot 2.2s ease-in-out infinite; }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
    ]]></style>
  </defs>

  <rect x="4" y="4" width="832" height="178" rx="12" fill="#0f151e" stroke="#2ea043" stroke-width="1.6" filter="url(#green-glow)"/>

  <g>{kicker_svg}</g>

  <!-- ACTIVE NOW status pill -->
  <rect x="698" y="18" width="114" height="24" rx="12" fill="#122b1e" stroke="#2ea043" stroke-width="1.2"/>
  <circle class="pulse-dot" cx="712" cy="30" r="3.6" fill="#3fb950"/>
  <text x="722" y="34" class="active-txt">ACTIVE NOW</text>

  <text x="28" y="72" class="title">{esc(data['name'])}</text>
  <text x="28" y="97" class="bio">{esc(secondary_line)}</text>
  {grad_cap}
  <text x="50" y="121" class="edu">{esc(truncate(EDUCATION, 64))}</text>

  <g>{"".join(pill_svg)}</g>

  <!-- Double-bordered live pixelated GitHub avatar -->
  <rect x="696" y="50" width="118" height="118" rx="4" fill="#f0f6fc"/>
  <rect x="699" y="53" width="112" height="112" rx="2" fill="#0a0d12"/>
  {avatar_block}
</svg>
"""


def build_stats_svg(data: dict) -> str:
    cards = [
        {
            "x": 3,
            "val": str(data["total_commits"]),
            "label": "COMMITS",
            "stroke": "#2e5c8a",
            "glow": "#388bfd",
            "icon": (
                '<g transform="translate(22, 33) scale(1.25)">'
                '<circle cx="6" cy="5" r="3" fill="none" stroke="#58a6ff" stroke-width="2"/>'
                '<circle cx="18" cy="5" r="3" fill="none" stroke="#58a6ff" stroke-width="2"/>'
                '<circle cx="12" cy="19" r="3" fill="none" stroke="#58a6ff" stroke-width="2"/>'
                '<path d="M6 8v2c0 3 6 3 6 6M18 8v2c0 3-6 3-6 6" fill="none" stroke="#58a6ff" stroke-width="2"/>'
                "</g>"
            ),
        },
        {
            "x": 216,
            "val": str(data["total_prs"]),
            "label": "PULL REQS",
            "stroke": "#25663b",
            "glow": "#3fb950",
            "icon": (
                '<g transform="translate(22, 33) scale(1.25)">'
                '<circle cx="6" cy="5" r="2.8" fill="none" stroke="#3fb950" stroke-width="2"/>'
                '<circle cx="6" cy="19" r="2.8" fill="none" stroke="#3fb950" stroke-width="2"/>'
                '<circle cx="18" cy="19" r="2.8" fill="none" stroke="#3fb950" stroke-width="2"/>'
                '<line x1="6" y1="8" x2="6" y2="16" stroke="#3fb950" stroke-width="2"/>'
                '<path d="M13 5h3a2 2 0 0 1 2 2v9" fill="none" stroke="#3fb950" stroke-width="2"/>'
                '<polyline points="15,2.5 12.5,5 15,7.5" fill="none" stroke="#3fb950" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                "</g>"
            ),
        },
        {
            "x": 429,
            "val": str(data["total_stars"]),
            "label": "STARS",
            "stroke": "#705921",
            "glow": "#e3b341",
            "icon": render_star(cx=38, cy=48, outer_r=13.5, fill="none", stroke="#f2cc60", stroke_width=2.2),
        },
        {
            "x": 642,
            "val": f"{data['best_streak']}D",
            "label": "BEST STREAK",
            "stroke": "#7a3e20",
            "glow": "#f97316",
            "icon": render_flame_icon(x=22, y=31, scale=1.42),
        },
    ]

    card_svgs = []
    for idx, c in enumerate(cards):
        cx = c["x"]
        card_svgs.append(
            f'<g transform="translate({cx}, 4)">'
            f'<rect x="0" y="0" width="195" height="90" rx="12" fill="#101620" stroke="{c["stroke"]}" stroke-width="1.4" filter="url(#glow-{idx})"/>'
            f'{c["icon"]}'
            f'<text x="72" y="47" class="stat-val">{esc(c["val"])}</text>'
            f'<text x="72" y="69" class="stat-lbl">{esc(c["label"])}</text>'
            f"</g>"
        )

    filters = "".join(
        f'<filter id="glow-{i}" x="-6%" y="-12%" width="112%" height="124%">'
        f'<feDropShadow dx="0" dy="0" stdDeviation="2.8" flood-color="{c["glow"]}" flood-opacity="0.24"/>'
        f"</filter>"
        for i, c in enumerate(cards)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 98" width="840" height="98" role="img" aria-label="GitHub Stats">
  <defs>
    {filters}
    <style><![CDATA[
      .stat-val {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 25px; font-weight: 800; fill: #f0f6fc; }}
      .stat-lbl {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 11px; fill: #8b949e; letter-spacing: 1.1px; }}
    ]]></style>
  </defs>
  {"".join(card_svgs)}
</svg>
"""


def build_projects_header_svg() -> str:
    heading = render_pixel_text("> FEATURED PROJECTS", x=4, y=9, pixel=2.3, gap=2.3, color="#3fb950", align="left")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 36" width="840" height="36" role="img" aria-label="Featured Projects">
  <g>{heading}</g>
  <line x1="278" y1="17" x2="836" y2="17" stroke="#254233" stroke-width="1.5" stroke-dasharray="4 6"/>
</svg>
"""


def build_identicon_svg(repo_name: str, accent_color: str, x0: int = 16, y0: int = 19) -> str:
    digest = hashlib.sha256(repo_name.encode("utf-8")).digest()
    bg_tint = shade_hex(accent_color, 0.28)
    cell = 9
    pad = 10
    pixels = [
        f'<rect x="{x0}" y="{y0}" width="92" height="92" rx="8" fill="{bg_tint}" stroke="{shade_hex(accent_color, 0.55)}" stroke-width="1"/>'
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
    if len(wrapped) > 2:
        wrapped = wrapped[:2]
        wrapped[1] = truncate(wrapped[1], 33)

    desc_tspans = []
    for idx, line in enumerate(wrapped):
        desc_tspans.append(
            f'<text x="124" y="{58 + idx * 17}" class="proj-desc">{esc(line)}</text>'
        )

    identicon = build_identicon_svg(name, lang_color)
    star_outline = render_star(cx=130, cy=108, outer_r=5.0, fill="none", stroke="#8b949e", stroke_width=1.2)
    lang_text_x = 390
    lang_icon = render_language_badge(lang_name, lang_color, right_x=lang_text_x, center_y=108)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 408 130" width="408" height="130" role="img" aria-label="Project {esc(name)}">
  <style><![CDATA[
    .proj-title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 15.5px; font-weight: 700; fill: #f0f6fc; }}
    .proj-desc {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; fill: #8b949e; }}
    .proj-meta {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 12px; fill: #8b949e; }}
  ]]></style>
  <rect x="1" y="1" width="406" height="128" rx="10" fill="#101620" stroke="#242e3d" stroke-width="1.4"/>

  <g>{identicon}</g>

  <text x="124" y="37" class="proj-title">{esc(truncate(name, 26))}</text>
  {"".join(desc_tspans)}

  {star_outline}
  <text x="141" y="112" class="proj-meta">{stars}</text>

  {lang_icon}
  <text x="{lang_text_x}" y="112" text-anchor="end" class="proj-meta">{esc(lang_name)}</text>
</svg>
"""


def build_activity_svg(data: dict) -> str:
    recent_weeks = data["weeks"][-26:]
    cells = []
    start_x = 28
    start_y = 54
    size = 13
    step = 16

    for col_idx, week in enumerate(recent_weeks):
        for row_idx, day in enumerate(week.get("contributionDays", [])):
            level = day.get("contributionLevel", "NONE")
            fill = CONTRIB_COLORS.get(level, "#1a2230")
            x = start_x + col_idx * step
            y = start_y + row_idx * step
            tip = f"{day['date']}: {day['contributionCount']} contributions"
            cells.append(
                f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill}">'
                f"<title>{esc(tip)}</title></rect>"
            )

    # Less [][][][][] More legend
    legend_levels = [
        CONTRIB_COLORS["NONE"],
        CONTRIB_COLORS["FIRST_QUARTILE"],
        CONTRIB_COLORS["SECOND_QUARTILE"],
        CONTRIB_COLORS["THIRD_QUARTILE"],
        CONTRIB_COLORS["FOURTH_QUARTILE"],
    ]
    legend_boxes = "".join(
        f'<rect x="{64 + i * 15}" y="182" width="11" height="11" rx="2" fill="{col}"/>'
        for i, col in enumerate(legend_levels)
    )

    kicker_svg = render_pixel_text("> ACTIVITY", x=28, y=24, pixel=2.0, gap=2.0, color="#3fb950", align="left")
    cur_lbl = "1 day" if data["current_streak"] == 1 else f"{data['current_streak']} days"
    best_lbl = "1 day" if data["best_streak"] == 1 else f"{data['best_streak']} days"
    yr_total = data["yearly_contributions"]
    yr_lbl = f"{yr_total} contribution" if yr_total == 1 else f"{yr_total} commits"

    # Progress bar scaled smoothly toward a 365-commit yearly milestone
    bar_total_w = 290.0
    ratio = min(1.0, max(0.08, yr_total / 365.0)) if yr_total > 0 else 0.04
    bar_fill_w = bar_total_w * ratio

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 218" width="840" height="218" role="img" aria-label="GitHub Activity">
  <defs>
    <linearGradient id="bar-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2ea043"/>
      <stop offset="100%" stop-color="#388bfd"/>
    </linearGradient>
    <style><![CDATA[
      .leg-txt {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 11px; fill: #8b949e; }}
      .act-lbl {{ font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 11.5px; fill: #8b949e; letter-spacing: 0.9px; }}
      .act-val {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 15px; font-weight: 700; fill: #f0f6fc; }}
    ]]></style>
  </defs>

  <rect x="1.5" y="1.5" width="837" height="215" rx="12" fill="#101620" stroke="#242e3d" stroke-width="1.5"/>

  <g>{kicker_svg}</g>

  <g id="heatmap">
    {"".join(cells)}
  </g>

  <!-- Less / More Legend -->
  <text x="28" y="191.5" class="leg-txt">Less</text>
  {legend_boxes}
  <text x="146" y="191.5" class="leg-txt">More</text>

  <!-- Subtle vertical divider -->
  <line x1="486" y1="52" x2="486" y2="196" stroke="#222b38" stroke-width="1.2"/>

  <!-- Right-hand stats summary -->
  <text x="518" y="76" class="act-lbl">CURRENT STREAK:</text>
  <text x="808" y="76" text-anchor="end" class="act-val">{esc(cur_lbl)}</text>

  <text x="518" y="112" class="act-lbl">BEST STREAK:</text>
  <text x="786" y="112" text-anchor="end" class="act-val">{esc(best_lbl)}</text>
  {render_flame_icon(x=792, y=97, scale=0.72)}

  <text x="518" y="148" class="act-lbl">THIS YEAR:</text>
  <text x="808" y="148" text-anchor="end" class="act-val">{esc(yr_lbl)}</text>

  <!-- Yearly progress bar -->
  <rect x="518" y="170" width="{bar_total_w:.0f}" height="8" rx="4" fill="#1c2432"/>
  <rect x="518" y="170" width="{bar_fill_w:.1f}" height="8" rx="4" fill="url(#bar-grad)"/>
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
    (ASSETS_DIR / "btn-github.svg").write_text(build_social_button_svg("GitHub", "github"), encoding="utf-8")
    (ASSETS_DIR / "btn-linkedin.svg").write_text(build_social_button_svg("LinkedIn", "linkedin"), encoding="utf-8")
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
