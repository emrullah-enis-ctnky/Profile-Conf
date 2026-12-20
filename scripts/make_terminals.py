import html
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "emrullah-enis-ctnky")
TOKEN = os.environ.get("GH_TOKEN", "")


def req_json(url: str, payload: dict | None = None):
    headers = {
        "User-Agent": "terminal-suite",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(request, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def term_frame(width: int, height: int, title: str, cmd: str, body: str, footer_cmd: str = "") -> str:
    esc_title = html.escape(title)
    esc_cmd = html.escape(cmd)
    footer = ""
    if footer_cmd:
        footer = (
            f'<text class="mono" x="24" y="{height - 20}">'
            f'<tspan fill="#58a6ff">~</tspan><tspan fill="#d2a8ff"> ❯ </tspan>'
            f'<tspan class="dim">{html.escape(footer_cmd)}</tspan>'
            f'<tspan class="cur">█</tspan></text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{esc_title}">
  <defs>
    <linearGradient id="visorGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="50%" stop-color="#64748b"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
    <radialGradient id="helmAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    .win {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .bar {{ fill: #161b22; }}
    .title {{ fill: #8b949e; font: 500 13px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .mono {{ font: 400 13.5px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #e6edf3; }}
    .bold {{ font: 700 13.5px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #e6edf3; }}
    .k {{ fill: #00e5a3; font-weight: 700; }}
    .k2 {{ fill: #58a6ff; font-weight: 700; }}
    .k3 {{ fill: #d2a8ff; font-weight: 700; }}
    .dim {{ fill: #8b949e; }}
    .ok {{ fill: #3fb950; }}
    .warn {{ fill: #d29922; }}
    .cur {{ fill: #e6edf3; animation: b 1.1s steps(1) infinite; }}
    @keyframes b {{ 50% {{ opacity: 0; }} }}
  </style>
  <rect class="win" x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10"/>
  <path class="bar" d="M11 1H{width - 11}A10 10 0 0 1 {width - 1} 11V36H1V11A10 10 0 0 1 11 1Z"/>
  <circle cx="24" cy="19" r="6" fill="#ff5f56"/><circle cx="44" cy="19" r="6" fill="#ffbd2e"/><circle cx="64" cy="19" r="6" fill="#27c93f"/>
  <text class="title" x="{width // 2}" y="23" text-anchor="middle">{esc_title}</text>
  <text class="mono" x="24" y="66"><tspan fill="#58a6ff">~</tspan><tspan fill="#d2a8ff"> ❯ </tspan><tspan class="bold">{esc_cmd}</tspan></text>
  {body}
  {footer}
</svg>
"""


def helmet_svg() -> str:
    return """<g transform="translate(36, 98)">
  <circle cx="105" cy="108" r="98" fill="url(#helmAura)"/>
  <circle cx="105" cy="108" r="92" fill="none" stroke="#1f2937" stroke-width="1.5"/>
  <!-- Helmet shell -->
  <path d="M44 104 C44 54, 70 30, 105 30 C140 30, 166 54, 166 104 L162 162 C161 174, 152 182, 140 184 L122 186 L116 138 L94 138 L88 186 L70 184 C58 182, 49 174, 48 162 Z"
        fill="#111827" stroke="url(#visorGrad)" stroke-width="3"/>
  <!-- Center ridge -->
  <path d="M96 31 L114 31 L111 112 L99 112 Z" fill="#1e293b" stroke="#94a3b8" stroke-width="1.2"/>
  <!-- T-visor -->
  <path d="M47 98 L163 98 L158 116 L118 118 L113 174 L97 174 L92 118 L52 116 Z"
        fill="#05070a" stroke="#475569" stroke-width="1.4"/>
  <!-- Cheek bevels -->
  <path d="M52 122 L88 126 L84 176 L67 173 Z" fill="#0f172a" stroke="#334155" stroke-width="1"/>
  <path d="M158 122 L122 126 L126 176 L143 173 Z" fill="#0f172a" stroke="#334155" stroke-width="1"/>
  <!-- Subtle specular highlight -->
  <path d="M62 62 C76 44, 96 38, 104 38" fill="none" stroke="#e2e8f0" stroke-width="2" stroke-linecap="round" opacity="0.55"/>
</g>"""


def main():
    user = req_json(f"https://api.github.com/users/{USER}")
    repos = req_json(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
    repo_list = repos if isinstance(repos, list) else []

    public_repos = user.get("public_repos", len(repo_list))
    followers = user.get("followers", 0)
    stars = sum(r.get("stargazers_count", 0) for r in repo_list)
    last_repo = repo_list[0]["name"] if repo_list else "n/a"

    contribs = "n/a"
    if TOKEN:
        try:
            gql = req_json(
                "https://api.github.com/graphql",
                {
                    "query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions}}}}",
                    "variables": {"l": USER},
                },
            )
            contribs = str(
                gql["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            )
        except Exception:
            contribs = "n/a"

    neo_rows = [
        ("OS", "CachyOS x86_64 (Linux)"),
        ("Shell", "fish + KDE/GNOME"),
        ("Role", "Computer Engineering @ TGU"),
        ("Focus", "Full-Stack Web · Android · Self-Host"),
        ("Repos", f"{public_repos} public · ★ {stars} · {followers} followers"),
        ("Activity", f"{contribs} contributions (1y)"),
    ]
    neo_body = helmet_svg() + '<g transform="translate(275, 106)">' + (
        f'<text class="bold" y="0"><tspan class="k">{html.escape(USER)}</tspan>@github</text>'
        '<text class="dim mono" y="18">--------------------------------------------------</text>'
        + "".join(
            f'<text class="mono" y="{44 + i * 28}"><tspan class="k">{html.escape(k)}: </tspan>{html.escape(v)}</text>'
            for i, (k, v) in enumerate(neo_rows)
        )
        + "</g>"
    )
    neo_svg = term_frame(960, 355, "enis@cachyos — neofetch", "neofetch", neo_body, "uptime --pretty # shipped when ready")

    stack_lines = [
        ("android/", "Kotlin · MVVM · Hilt · ViewBinding", "ok"),
        ("games/",   "Godot Engine · GDScript", "k2"),
        ("native/",  "C++ · Qt Framework", "k3"),
        ("autom/",   "Python · n8n · Telegram bots", "warn"),
        ("env/",     "fish · bash · git · CachyOS / Debian", "dim"),
    ]
    stack_body = '<g transform="translate(24, 102)">' + "".join(
        f'<text class="mono" y="{i * 28}">'
        f'<tspan class="{cls}" xml:space="preserve">{html.escape(folder.ljust(11))}</tspan>'
        f'<tspan>{html.escape(desc)}</tspan></text>'
        for i, (folder, desc, cls) in enumerate(stack_lines)
    ) + "</g>"
    stack_svg = term_frame(960, 285, "enis@cachyos — ~/arsenal", "ls -la ~/arsenal", stack_body)

    ship_lines = [
        ("ORG",   "Software-Guardians  (founder / open source)"),
        ("APP",   "CVCraft             (Google Play · solo build)"),
        ("WEB",   "TryFinally          (self-hosted workspace)"),
        ("PUSH",  f"latest repo: {last_repo}"),
        ("MEDIA", "Dijital Sipahi      (YouTube)"),
    ]
    ship_body = '<g transform="translate(24, 102)">' + "".join(
        f'<text class="mono" y="{i * 28}">'
        f'<tspan class="k2">[ {html.escape(tag.ljust(5))} ] </tspan>'
        f'<tspan>{html.escape(val)}</tspan></text>'
        for i, (tag, val) in enumerate(ship_lines)
    ) + "</g>"
    ship_svg = term_frame(960, 285, "enis@cachyos — status", "git status --short", ship_body, "exit 0")

    out = Path("assets")
    out.mkdir(exist_ok=True)
    (out / "term-neofetch.svg").write_text(neo_svg, encoding="utf-8")
    (out / "term-stack.svg").write_text(stack_svg, encoding="utf-8")
    (out / "term-ship.svg").write_text(ship_svg, encoding="utf-8")


if __name__ == "__main__":
    main()