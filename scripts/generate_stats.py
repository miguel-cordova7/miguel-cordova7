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
  </defs>

  <!-- Marco completo con degradado y fondo transparente (sin relleno) -->
  <rect x="1" y="1" width="493" height="193" rx="8" fill="none" stroke="url(#accentGrad)" stroke-width="1.5"/>

  <!-- Divisores Verticales sutiles -->
  <line x1="165" y1="35" x2="165" y2="162" stroke="#0055FF" stroke-opacity="0.35" stroke-width="1.2"/>
  <line x1="330" y1="35" x2="330" y2="162" stroke="#0055FF" stroke-opacity="0.35" stroke-width="1.2"/>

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
  <circle cx="247.5" cy="78" r="36" fill="none" stroke="url(#accentGrad)" stroke-width="4" stroke-linecap="round" stroke-dasharray="186 40.2" transform="rotate(-58 247.5 78)"/>
  
  <!-- Ícono de Fuego en la apertura superior del anillo -->
  <svg x="235.5" y="28" width="24" height="24" viewBox="0 0 24 24">
    <path fill="url(#accentGrad)" fill-rule="evenodd" d="M13.5 2C13.5 2 14.5 6.5 11.5 9.5C9.5 11.5 8 10 8 10C6.5 12 6 14.2 6 16C6 19.3 8.7 22 12 22C15.3 22 18 19.3 18 16C18 11 13.5 2 13.5 2ZM12 20C10.3 20 9 18.7 9 17C9 15.5 10.2 14 11.5 13C11.5 13 11.8 15 13 15C14.2 15 15 16 15 17C15 18.7 13.7 20 12 20Z"/>
  </svg>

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
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open("assets/stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    contributions, commits, prs = fetch_github_stats()
    generate_svg(contributions, commits, prs)
    print(f"SVG generado: {contributions} contribuciones, {commits} commits, {prs} PRs.")
