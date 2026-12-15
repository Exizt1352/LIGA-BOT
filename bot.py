import os, requests

KEY = os.environ["RIOT_KEY"]
HOOK = os.environ["DISCORD_WEBHOOK"]
MSG = os.environ.get("MESSAGE_ID", "")
PLAYERS = [("Exizt", "2137"), ("Monox", "Monox"),("Stargazing", "unI"), ("ROGALLL", "ZAC")]  # Riot ID: nazwa + tag
H = {"X-Riot-Token": KEY}
TIERS = ["IRON","BRONZE","SILVER","GOLD","PLATINUM","EMERALD","DIAMOND"]
DIVS = {"IV":0,"III":1,"II":2,"I":3}

def abs_lp(e):
    if e["tier"] in TIERS:
        return TIERS.index(e["tier"])*400 + DIVS[e["rank"]]*100 + e["leaguePoints"]
    return 2800 + e["leaguePoints"]  # Master+

def get(url):
    r = requests.get(url, headers=H); r.raise_for_status(); return r.json()

rows = []
for name, tag in PLAYERS:
    try:
        puuid = get(f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{name}/{tag}")["puuid"]
        entries = get(f"https://euw1.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}")
        solo = next((e for e in entries if e["queueType"] == "RANKED_SOLO_5x5"), None)
        if solo:
            w, l = solo["wins"], solo["losses"]
            rank = f'{solo["tier"].title()} {solo["rank"]}' if solo["tier"] in TIERS else solo["tier"].title()
            rows.append((abs_lp(solo), name, rank, solo["leaguePoints"], f"{round(100*w/(w+l))}% ({w+l})"))
        else:
            rows.append((-1, name, "Unranked", 0, "-"))
    except Exception as ex:
        print("blad", name, ex)

rows.sort(reverse=True)
lines = [f'{"#":<3}{"Gracz":<16}{"Ranga":<14}{"LP":>5}  WR']
for i, (_, n, r, lp, wr) in enumerate(rows, 1):
    lines.append(f"{i:<3}{n[:15]:<16}{r:<14}{lp:>5}  {wr}")
text = "🏆 **Leaderboard LP**\n```\n" + "\n".join(lines) + "\n```"

if MSG:
    requests.patch(f"{HOOK}/messages/{MSG}", json={"content": text}).raise_for_status()
else:
    r = requests.post(HOOK + "?wait=true", json={"content": text}); r.raise_for_status()
    print("MESSAGE_ID =", r.json()["id"])
