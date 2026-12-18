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
    svg = f"""<svg width="495" height="145" viewBox="0 0 495 145" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0055FF"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050814"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>
  </defs>

  <!-- Fondo y Borde -->
  <rect x="0.5" y="0.5" width="494" height="144" rx="8" fill="url(#bgGrad)" stroke="#1F2937"/>
  <rect x="0" y="0" width="495" height="3" rx="1.5" fill="url(#accentGrad)"/>

  <!-- Título sutil -->
  <text x="24" y="30" fill="#8B949E" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="11" font-weight="600" letter-spacing="1.5">
    GITHUB ACTIVITY OVERVIEW (LAST 12 MONTHS)
  </text>

  <!-- Columna 1: Total Contributions -->
  <text x="82" y="82" text-anchor="middle" fill="#00E5FF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="30" font-weight="700">
    {total_contributions}
  </text>
  <text x="82" y="108" text-anchor="middle" fill="#C9D1D9" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="12" font-weight="600">
    Total Contributions
  </text>

  <!-- Divisor 1 -->
  <line x1="165" y1="50" x2="165" y2="120" stroke="#1F2937" stroke-width="1"/>

  <!-- Columna 2: Commits -->
  <text x="247" y="82" text-anchor="middle" fill="#FFFFFF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="30" font-weight="700">
    {total_commits}
  </text>
  <text x="247" y="108" text-anchor="middle" fill="#C9D1D9" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="12" font-weight="600">
    Commits
  </text>

  <!-- Divisor 2 -->
  <line x1="330" y1="50" x2="330" y2="120" stroke="#1F2937" stroke-width="1"/>

  <!-- Columna 3: Pull Requests -->
  <text x="412" y="82" text-anchor="middle" fill="#007BFF" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="30" font-weight="700">
    {total_prs}
  </text>
  <text x="412" y="108" text-anchor="middle" fill="#C9D1D9" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="12" font-weight="600">
    Pull Requests
  </text>
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open("assets/stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    contributions, commits, prs = fetch_github_stats()
    generate_svg(contributions, commits, prs)
    print(f"SVG generado: {contributions} contribuciones, {commits} commits, {prs} PRs.")
