import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "miguel-cordova7")
TOKEN = os.environ.get("STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")

QUERY = """
query($username: String!) {
  user(login: $username) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""


def fetch_github_stats():
    url = "https://api.github.com/graphql"
    payload = json.dumps({"query": QUERY, "variables": {"username": USERNAME}}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Python-Stats-Generator",
    }
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"Error en GraphQL API: {data['errors']}")

    contrib = data["data"]["user"]["contributionsCollection"]
    total_contributions = contrib["contributionCalendar"]["totalContributions"]
    total_commits = contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"]
    total_prs = contrib["totalPullRequestContributions"]
    return total_contributions, total_commits, total_prs


def generate_svg(total_contributions, total_commits, total_prs):
    svg = f"""<svg width="495" height="195" viewBox="0 0 495 195" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0055FF"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050814"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="0" y="0" width="495" height="195" rx="8"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cardClip)">
    <!-- Fondo y Borde -->
    <rect x="0.5" y="0.5" width="494" height="194" rx="8" fill="url(#bgGrad)" stroke="#1F2937"/>
    <!-- Línea horizontal superior con degradado -->
    <rect x="0" y="0" width="495" height="3.5" fill="url(#accentGrad)"/>

    <!-- Divisores Verticales -->
    <line x1="165" y1="35" x2="165" y2="162" stroke="#1F2937" stroke-width="1.2"/>
    <line x1="330" y1="35" x2="330" y2="162" stroke="#1F2937" stroke-width="1.2"/>

    <!-- Columna Izquierda: Total Contributions -->
    <text x="82.5" y="88" text-anchor="middle" fill="#00E5FF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="30" font-weight="700">
      {total_contributions}
    </text>
    <text x="82.5" y="122" text-anchor="middle" fill="#C9D1D9" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" font-weight="600">
      Total Contributions
    </text>
    <text x="82.5" y="146" text-anchor="middle" fill="#8B949E" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="11">
      Last 12 Months
    </text>

    <!-- Columna Central: Anillo Destacado (Total Commits) -->
    <circle cx="247.5" cy="78" r="36" stroke="url(#accentGrad)" stroke-width="4" stroke-linecap="round" stroke-dasharray="186 40.2" transform="rotate(-58 247.5 78)"/>
    
    <!-- Ícono Git Commit en la apertura superior del anillo -->
    <line x1="236" y1="42" x2="242.5" y2="42" stroke="#00E5FF" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="252.5" y1="42" x2="259" y2="42" stroke="#00E5FF" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="247.5" cy="42" r="5" stroke="#00E5FF" stroke-width="2.5" fill="#080C16"/>

    <text x="247.5" y="87" text-anchor="middle" fill="#FFFFFF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="28" font-weight="700">
      {total_commits}
    </text>
    <text x="247.5" y="138" text-anchor="middle" fill="#00E5FF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" font-weight="700">
      Total Commits
    </text>
    <text x="247.5" y="158" text-anchor="middle" fill="#8B949E" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="11">
      Public &amp; Private
    </text>

    <!-- Columna Derecha: Pull Requests -->
    <text x="412.5" y="88" text-anchor="middle" fill="#007BFF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="30" font-weight="700">
      {total_prs}
    </text>
    <text x="412.5" y="122" text-anchor="middle" fill="#C9D1D9" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" font-weight="600">
      Pull Requests
    </text>
    <text x="412.5" y="146" text-anchor="middle" fill="#8B949E" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="11">
      Code Reviews &amp; PRs
    </text>
  </g>
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open("assets/stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    contributions, commits, prs = fetch_github_stats()
    generate_svg(contributions, commits, prs)
    print(f"SVG generado: {contributions} contribuciones, {commits} commits, {prs} PRs.")
