import json
import os
from pathlib import Path
import urllib.error
import urllib.request

TOKEN = os.environ.get("BZZOIRO_TOKEN", "").strip()
BASE = "https://sports.bzzoiro.com/api/v2"
TEAM_ID = 1298


def fetch_json(path: str):
  if not TOKEN:
    print("Erreur : variable BZZOIRO_TOKEN non définie.")
    return None
  url = f"{BASE}{path}"
  req = urllib.request.Request(
      url,
      headers={
          "Accept": "application/json",
          "Authorization": f"Token {TOKEN}",
      },
  )
  try:
    with urllib.request.urlopen(req, timeout=15) as resp:
      return json.loads(resp.read().decode("utf-8"))
  except urllib.error.HTTPError as err:
    print(f"Erreur HTTP {err.code} sur {path} : {err.reason}")
    return None
  except Exception as err:
    print(f"Erreur sur {path} : {err}")
    return None


def main() -> None:
  data = fetch_json(f"/events/?team_id={TEAM_ID}&limit=100")
  results = data.get("results", []) if isinstance(data, dict) else []

  finished = [
      m
      for m in results
      if isinstance(m, dict)
      and str(m.get("status", "")).lower() == "finished"
  ]
  finished.sort(key=lambda m: str(m.get("event_date") or ""))

  if not finished:
    print("Aucun match terminé trouvé.")
    return

  match = finished[-1]
  event_id = match.get("id")
  lineups_data = fetch_json(f"/events/{event_id}/lineups/") or {}
  lineups = lineups_data.get("lineups") or {}

  side = None
  for key in ("home", "away"):
    obj = lineups.get(key)
    if isinstance(obj, dict) and obj.get("team_id") == TEAM_ID:
      side = obj
      break

  titulaires = []
  for p in (side.get("players") or []) if isinstance(side, dict) else []:
    if isinstance(p, dict):
      titulaires.append({
          "id": p.get("id"),
          "name": (p.get("name") or "").strip(),
          "position": p.get("position"),
          "jersey_number": p.get("jersey_number"),
          "captain": bool(p.get("captain")),
      })

  payload = {
      "match_id": event_id,
      "date": match.get("event_date"),
      "home_team": match.get("home_team"),
      "away_team": match.get("away_team"),
      "home_score": match.get("home_score"),
      "away_score": match.get("away_score"),
      "formation": side.get("formation") if isinstance(side, dict) else None,
      "titulaires": titulaires,
  }

  Path("match_compo.json").write_text(
      json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
  )
  print(f"OK -> match_compo.json créé ({len(titulaires)} titulaires).")


if __name__ == "__main__":
  main()