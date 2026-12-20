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
    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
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
  <style>
    .win {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .bar {{ fill: #161b22; }}
    .title {{ fill: #8b949e; font: 500 13px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .mono {{ font: 400 13.5px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #e6edf3; }}
    .bold {{ font: 700 13.5px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #e6edf3; }}
    .ascii {{ font: 600 12px "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #00e5a3; }}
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

    # Temiz, hizalı CachyOS 'C' (yamukluk yok)
    c_lines = [
        "  █████████████████████",
        "██░░░░░░░░░░░░░░░░░░░██",
        "██░░  █████████████  ░░██",
        "██░░  ██         ██  ░░██",
        "██░░  ██         ░░  ░░██",
        "██░░  ██             ░░██",
        "██░░  ██     ████    ░░██",
        "██░░  ██     ████    ░░██",
        "██░░  ██             ░░██",
        "██░░  ██         ░░  ░░██",
        "██░░  ██         ██  ░░██",
        "██░░  █████████████  ░░██",
        "██░░░░░░░░░░░░░░░░░░░██",
        "  █████████████████████",
    ]
    ascii_svg = "\n".join(
        f'<text class="ascii" x="28" y="{108 + i * 16}" xml:space="preserve">{html.escape(line)}</text>'
        for i, line in enumerate(c_lines)
    )

    neo_rows = [
        ("OS", "CachyOS x86_64 (pacman -Syu yapmaya üşenince bile hızlı)"),
        ("Shell", "fish + kde/gnome · #1 Linux fanboy"),
        ("Role", "TAÜ Bilgisayar Müh. · open-source sipahi"),
        ("Mood", "kahve soğuyana kadar çalışıyor"),
        ("Repos", f"{public_repos} public · ★ {stars} · {followers} takipçi"),
        ("1y Commits", f"{contribs} (streak sormayın, kalp kırılır)"),
    ]
    neo_body = ascii_svg + '<g transform="translate(310, 108)">' + (
        f'<text class="bold" y="0"><tspan class="k">{html.escape(USER)}</tspan>@github</text>'
        '<text class="dim mono" y="18">--------------------------------------------------</text>'
        + "".join(
            f'<text class="mono" y="{44 + i * 28}"><tspan class="k">{html.escape(k)}: </tspan>{html.escape(v)}</text>'
            for i, (k, v) in enumerate(neo_rows)
        )
        + "</g>"
    )
    neo_svg = term_frame(960, 365, "enis@cachyos — neofetch", "neofetch", neo_body, "# commit düzeni opsiyonel")

    stack_lines = [
        ("android/", "Kotlin · MVVM · Hilt · ViewBinding", "ok"),
        ("games/",   "Godot Engine · GDScript (sahne korkusu yok)", "k2"),
        ("native/",  "C++ · Qt Framework", "k3"),
        ("bots/",    "Python · n8n · Telegram otomasyon", "warn"),
        ("shell/",   "fish · bash · git · linux/debian", "dim"),
    ]
    stack_body = '<g transform="translate(24, 102)">' + "".join(
        f'<text class="mono" y="{i * 28}">'
        f'<tspan class="{cls}" xml:space="preserve">{html.escape(folder.ljust(11))}</tspan>'
        f'<tspan>{html.escape(desc)}</tspan></text>'
        for i, (folder, desc, cls) in enumerate(stack_lines)
    ) + "</g>"
    stack_svg = term_frame(960, 290, "enis@cachyos — ~/arsenal", "ls -la ~/arsenal", stack_body)

    ship_lines = [
        ("ORG",   "Software-Guardians  (kurucu / açık kaynak)"),
        ("APP",   "Lexiona             (AI İngilizce mobil deneyim)"),
        ("WEB",   "TryFinally          (self-host kafası, az drama)"),
        ("PUSH",  f"son dokunuş: {last_repo}"),
        ("MEDIA", "Dijital Sipahi      (YouTube · eski adı Teknoloji Muhafızı)"),
    ]
    ship_body = '<g transform="translate(24, 102)">' + "".join(
        f'<text class="mono" y="{i * 28}">'
        f'<tspan class="k2">[ {html.escape(tag.ljust(5))} ] </tspan>'
        f'<tspan>{html.escape(val)}</tspan></text>'
        for i, (tag, val) in enumerate(ship_lines)
    ) + "</g>"
    ship_svg = term_frame(960, 290, "enis@cachyos — status", "git status --short", ship_body, "echo 'one commit at a time'")

    out = Path("assets")
    out.mkdir(exist_ok=True)
    (out / "term-neofetch.svg").write_text(neo_svg, encoding="utf-8")
    (out / "term-stack.svg").write_text(stack_svg, encoding="utf-8")
    (out / "term-ship.svg").write_text(ship_svg, encoding="utf-8")


if __name__ == "__main__":
    main()