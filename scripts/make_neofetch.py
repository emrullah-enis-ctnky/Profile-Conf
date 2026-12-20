import html
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ["GH_USER"]
TOKEN = os.environ.get("GH_TOKEN", "")


def req_json(url: str, payload: dict | None = None):
    headers = {
        "User-Agent": "neofetch-action",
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


def main():
    user = req_json(f"https://api.github.com/users/{USER}")
    repos = req_json(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")

    repo_list = repos if isinstance(repos, list) else []
    public_repos = user.get("public_repos", len(repo_list))
    followers = user.get("followers", 0)
    stars = sum(r.get("stargazers_count", 0) for r in repo_list)
    last_repo = repo_list[0]["name"] if repo_list else "n/a"

    contributions = "n/a"
    if TOKEN:
        try:
            gql = req_json(
                "https://api.github.com/graphql",
                {
                    "query": """
                    query($login: String!) {
                      user(login: $login) {
                        contributionsCollection {
                          contributionCalendar {
                            totalContributions
                          }
                        }
                      }
                    }
                    """,
                    "variables": {"login": USER},
                },
            )
            contributions = str(
                gql["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            )
        except Exception:
            contributions = "n/a"

    ascii_lines = [
        "       .-------------------------:",
        "      .+========================.",
        "     :++===++==================-       :++-",
        "    :*++====+++++=============-        .==:",
        "   -*+++=====+***++==========:",
        "  =*++++========------------:",
        "  =*+++++=====-                     ...",
        ".+*+++++=-===:                    .=+++=:",
        ":++++=====-==:                     -*****+",
        ":++========-=.                      .=+**+.",
        ".+==========-.                          .",
        " :+++++++====-                                .--==.",
        "  :++==========.                             :+++++++:",
        "   .-===========.                            =*****+*+",
        "    .-===========:                           .+*****+:",
        "      -=======++++:::::::::::::::::::::::::-:  .---:",
        "       :======++++====+++******************=.",
        "        :=====+++==========++++++++++++++*-",
    ]

    rows = [
        ("OS", "CachyOS x86_64"),
        ("Host", "HP Victus 15 (24GB DDR4)"),
        ("CPU / GPU", "Ryzen 7 5800H · RTX 3050 Ti"),
        ("Shell / Ed", "fish · Zed"),
        ("Repos", f"{public_repos} public · ★ {stars}"),
        ("Followers", str(followers)),
        ("Contributions", f"{contributions} (1y)"),
        ("Last Push", last_repo),
        ("Projects", "CVCraft · TryFinally"),
        ("Org", "Software-Guardians"),
    ]

    ascii_svg = "\n".join(
        f'<text class="ascii" y="{i * 16}">{html.escape(line)}</text>'
        for i, line in enumerate(ascii_lines)
    )
    rows_svg = "\n".join(
        f'<text class="mono" y="{42 + i * 23}">'
        f'<tspan class="key">{html.escape(k)}: </tspan>'
        f'<tspan class="val">{html.escape(v)}</tspan></text>'
        for i, (k, v) in enumerate(rows)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 435" width="100%" role="img" aria-label="{html.escape(USER)} CachyOS neofetch">
  <style>
    .win {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .bar {{ fill: #161b22; }}
    .title {{ fill: #8b949e; font: 500 13px ui-monospace, SFMono-Regular, Menlo, monospace; }}
    .mono {{ font: 400 13.5px ui-monospace, SFMono-Regular, Menlo, monospace; }}
    .bold {{ font: 700 13.5px ui-monospace, SFMono-Regular, Menlo, monospace; }}
    .ascii {{ fill: #00e5a3; font: 600 12.5px ui-monospace, SFMono-Regular, Menlo, monospace; white-space: pre; }}
    .key {{ fill: #00e5a3; font-weight: 700; }}
    .val {{ fill: #e6edf3; }}
    .dim {{ fill: #8b949e; }}
    .cur {{ fill: #e6edf3; animation: b 1.1s steps(1) infinite; }}
    @keyframes b {{ 50% {{ opacity: 0; }} }}
  </style>
  <rect class="win" x="1" y="1" width="938" height="433" rx="10"/>
  <path class="bar" d="M11 1H929A10 1 0 0 1 939 11V36H1V11A10 1 0 0 1 11 1Z"/>
  <circle cx="24" cy="19" r="6" fill="#ff5f56"/><circle cx="44" cy="19" r="6" fill="#ffbd2e"/><circle cx="64" cy="19" r="6" fill="#27c93f"/>
  <text class="title" x="470" y="23" text-anchor="middle">enis27@cachyos-hp-victus: ~ — fish</text>
  <text class="mono" x="28" y="68"><tspan fill="#58a6ff">~</tspan><tspan fill="#d2a8ff"> ❯ </tspan><tspan class="val">fastfetch</tspan></text>
  <g transform="translate(28, 102)">{ascii_svg}</g>
  <g transform="translate(475, 102)">
    <text class="bold" y="0"><tspan class="key">{html.escape(USER)}</tspan><tspan class="val">@github</tspan></text>
    <text class="mono dim" y="18">------------------------------------</text>
    {rows_svg}
    <g transform="translate(0, 286)">
      <rect x="0" y="0" width="26" height="13" rx="2" fill="#21262d"/>
      <rect x="28" y="0" width="26" height="13" rx="2" fill="#ff7b72"/>
      <rect x="56" y="0" width="26" height="13" rx="2" fill="#3fb950"/>
      <rect x="84" y="0" width="26" height="13" rx="2" fill="#d29922"/>
      <rect x="112" y="0" width="26" height="13" rx="2" fill="#58a6ff"/>
      <rect x="140" y="0" width="26" height="13" rx="2" fill="#bc8cff"/>
      <rect x="168" y="0" width="26" height="13" rx="2" fill="#00e5a3"/>
      <rect x="196" y="0" width="26" height="13" rx="2" fill="#e6edf3"/>
    </g>
  </g>
  <text class="mono" x="28" y="414"><tspan fill="#58a6ff">~</tspan><tspan fill="#d2a8ff"> ❯ </tspan></text>
  <rect class="cur" x="58" y="401" width="9" height="16"/>
</svg>
"""

    out = Path("neofetch.svg")
    out.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
