"""Fetch real profile data into data/profile.json. Needs GITHUB_TOKEN (standard library only)."""
import json, os, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = os.environ.get("PROFILE_USER", "kumarswamynaidu09")
FEATURED = ["Spawn-Plus", "clevora", "Siren", "SkillDeck-",
            "INSOMNIA-Personal-Time-Analytics-and-Lost-Hour-Detection-System", "Aura-Connect"]

QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date weekday contributionCount contributionLevel}}}}
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount
  nodes{name description url isFork stargazerCount forkCount pushedAt primaryLanguage{name color}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
res = json.load(urllib.request.urlopen(req, timeout=30))
if res.get("errors") or not res.get("data", {}).get("user"):
    raise SystemExit(f"GitHub API error: {res.get('errors')}")

user = res["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
repos = {r["name"]: r for r in user["repositories"]["nodes"]}
langs = {}
for r in repos.values():
    if not r["isFork"] and r["primaryLanguage"]:
        n = r["primaryLanguage"]["name"]
        langs[n] = langs.get(n, 0) + 1

out = {
    "user": USER,
    "total": cal["totalContributions"],
    "weeks": [[[d["date"], d["weekday"], d["contributionCount"], levels.index(d["contributionLevel"])]
               for d in w["contributionDays"]] for w in cal["weeks"]],
    "public_repos": user["repositories"]["totalCount"],
    "original_repos": sum(not r["isFork"] for r in repos.values()),
    "languages": sorted(langs.items(), key=lambda kv: (-kv[1], kv[0])),
    "projects": [{
        "name": n, "description": repos[n]["description"] or "", "url": repos[n]["url"],
        "language": (repos[n]["primaryLanguage"] or {}).get("name", ""),
        "stars": repos[n]["stargazerCount"], "forks": repos[n]["forkCount"],
        "pushed": repos[n]["pushedAt"][:10]} for n in FEATURED if n in repos],
}
(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data/profile.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(out["total"], "contributions,", len(out["weeks"]), "weeks,", len(out["projects"]), "projects")
