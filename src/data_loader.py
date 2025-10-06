# src/data_loader.py
import datetime as dt
import numpy as np
import pandas as pd
import requests

JOLPICA = "https://api.jolpi.ca/ergast/f1"

# src/data_loader.py (solo esta función)
import datetime as dt
import pandas as pd
import requests

JOLPICA = "https://api.jolpi.ca/ergast/f1"

class DataLoader:
    def __init__(self): pass

    def get_next_race_info(self):
        """Devuelve info de la próxima carrera + lat/lng del circuito (para el mapa)."""
        year = dt.datetime.utcnow().year
        r = requests.get(f"{JOLPICA}/{year}.json?limit=2000", timeout=20)
        r.raise_for_status()
        races = r.json()["MRData"]["RaceTable"]["Races"]
        if not races:
            # fallback: temporada anterior
            year -= 1
            r = requests.get(f"{JOLPICA}/{year}.json?limit=2000", timeout=20)
            r.raise_for_status()
            races = r.json()["MRData"]["RaceTable"]["Races"]

        df = []
        for rc in races:
            loc = rc.get("Circuit", {}).get("Location", {})
            df.append({
                "year": int(rc.get("season", year)),
                "round": int(rc.get("round", 0)),
                "name": rc.get("raceName", ""),
                "date": pd.to_datetime(rc.get("date")).date().isoformat(),
                "circuit": rc.get("Circuit", {}).get("circuitName", ""),
                "location": loc.get("locality", ""),
                "country": loc.get("country", ""),
                "lat": float(loc.get("lat", "0") or 0),
                "lng": float(loc.get("long", "0") or 0),
                "circuitId": rc.get("Circuit", {}).get("circuitId", "")
            })
        sdf = pd.DataFrame(df).sort_values("round")

        today = pd.Timestamp.utcnow().tz_localize(None).date().isoformat()
        nxt = sdf[sdf["date"] > today].iloc[0] if not sdf[sdf["date"] > today].empty else sdf.iloc[-1]

        return {
            "year": int(nxt["year"]),
            "round": int(nxt["round"]),
            "name": str(nxt["name"]),
            "date": str(nxt["date"]),
            "circuit": str(nxt["circuit"]),
            "location": str(nxt["location"]),
            "country": str(nxt["country"]),
            "lat": float(nxt["lat"]),
            "lng": float(nxt["lng"]),
            "circuitId": str(nxt["circuitId"]),
            # si ya calculas laps en otro lado, mantenlo; si no, deja 0 o quítalo
            "laps": 0
        }


def _schedule(year: int) -> pd.DataFrame:
    """Calendario por REST (ligero y estable)."""
    r = requests.get(f"{JOLPICA}/{year}.json?limit=2000", timeout=30)
    r.raise_for_status()
    races = r.json()["MRData"]["RaceTable"]["Races"]
    rows = []
    for i, rc in enumerate(races, start=1):
        rows.append({
            "year": int(rc.get("season", year)),
            "round": int(rc.get("round", i)),
            "name": rc.get("raceName", f"Round {i}"),
            "date": pd.to_datetime(rc.get("date")),
            "circuit": rc.get("Circuit", {}).get("circuitName", ""),
            "location": rc.get("Circuit", {}).get("Location", {}).get("locality", "")
        })
    return pd.DataFrame(rows).sort_values("round")

def _results(year: int, rnd: int) -> pd.DataFrame:
    r = requests.get(f"{JOLPICA}/{year}/{rnd}/results.json?limit=1000", timeout=30)
    r.raise_for_status()
    races = r.json()["MRData"]["RaceTable"]["Races"]
    rows = []
    for rc in races:
        ev = rc.get("raceName", f"Round {rnd}")
        d = pd.to_datetime(rc.get("date"))
        for res in rc.get("Results", []):
            drv = res["Driver"]; cons = res["Constructor"]
            code = drv.get("code") or drv["familyName"][:3].upper()
            rows.append({
                "year": year, "round": rnd, "eventName": ev, "date": d,
                "driver": code, "team": cons["name"],
                "grid": int(res.get("grid", 20) or 20),
                "position": int(res.get("position", 99) or 99),
                "points": float(res.get("points", 0.0) or 0.0),
            })
    return pd.DataFrame(rows)

def _qualy(year: int, rnd: int) -> pd.DataFrame:
    r = requests.get(f"{JOLPICA}/{year}/{rnd}/qualifying.json?limit=1000", timeout=30)
    r.raise_for_status()
    races = r.json()["MRData"]["RaceTable"]["Races"]
    rows = []
    for rc in races:
        for q in rc.get("QualifyingResults", []):
            drv = q["Driver"]
            code = drv.get("code") or drv["familyName"][:3].upper()
            rows.append({
                "year": year, "round": rnd, "driver": code,
                "qpos": int(q.get("position", np.nan)) if q.get("position") else np.nan
            })
    return pd.DataFrame(rows)

def _build_features(res: pd.DataFrame, qlf: pd.DataFrame) -> pd.DataFrame:
    """Misma ingeniería del cuaderno: respeta nombres/semántica."""
    df = res.sort_values(["year","round","driver"]).copy()

    # tipos y saneo
    df["points"] = pd.to_numeric(df["points"], errors="coerce").fillna(0.0)
    df["grid"]   = pd.to_numeric(df["grid"],   errors="coerce").fillna(20).astype(int)

    # señales piloto
    df["drv_pts_prev"] = df.groupby("driver")["points"].shift(1).fillna(0)
    df["drv_last3"] = df.groupby("driver")["points"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["drv_last5"] = df.groupby("driver")["points"].transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean())

    # señales equipo
    df["team_last3"] = df.groupby("team")["points"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["team_last5"] = df.groupby("team")["points"].transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean())

    # acumulado temporada (previo)
    df["season_pts_sofar"] = df.groupby(["year","driver"])["points"].transform(lambda s: s.shift(1).cumsum()).fillna(0)

    # historial del mismo evento
    df["pos_hist_event"] = df.groupby(["driver","eventName"])["position"].transform(
        lambda s: s.shift(1).expanding().mean()
    )
    df["pos_hist_event"] = df["pos_hist_event"].fillna(df["position"].median())

    # qualy previa y rolling (con fallback a grid)
    if not qlf.empty:
        q = qlf.sort_values(["driver","year","round"]).copy()
        q["qpos_prev"] = q.groupby("driver")["qpos"].shift(1)
        q["qualy_last3"] = q.groupby("driver")["qpos"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
        q["qualy_last5"] = q.groupby("driver")["qpos"].transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean())
        q_small = q[["year","round","driver","qpos_prev","qualy_last3","qualy_last5"]]
        df = df.merge(q_small, on=["year","round","driver"], how="left")
    else:
        df["qpos_prev"] = np.nan
        df["qualy_last3"] = np.nan
        df["qualy_last5"] = np.nan

    fallback_last3 = df.groupby("driver")["grid"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    fallback_last5 = df.groupby("driver")["grid"].transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean())
    df["qualy_last3"] = df["qualy_last3"].fillna(fallback_last3)
    df["qualy_last5"] = df["qualy_last5"].fillna(fallback_last5)

    return df

class DataLoader:
    """Solo lo necesario para el front: próxima carrera + features consistentes."""
    def __init__(self):
        pass

    def get_next_race_info(self):
        y = dt.datetime.utcnow().year
        sch = _schedule(y)
        now = pd.Timestamp.utcnow().tz_localize(None)
        nxt = sch[sch["date"] > now].iloc[0] if not sch[sch["date"] > now].empty else sch.iloc[-1]
        return {
            "year": int(nxt["year"]),
            "round": int(nxt["round"]),
            "name": str(nxt["name"]),
            "date": str(pd.to_datetime(nxt["date"]).date()),
            "circuit": str(nxt["circuit"]),
            "laps": 58 if "Albert Park" in str(nxt["circuit"]) else 50,  # opcional/placeholder
            "location": str(nxt["location"]),
        }

    def create_features_for_next_race(self, drivers_3letter: list[str], expected_cols: list[str]) -> pd.DataFrame:
        """Reconstruye EXACTAMENTE las 11 columnas esperadas por el imputer/scaler del modelo entrenado."""
        info = self.get_next_race_info()
        y, r = int(info["year"]), int(info["round"])

        # Trae histórico de esa temporada (hasta round-1)
        sch = _schedule(y)
        past_rounds = sch[sch["round"] < r]["round"].tolist()
        if not past_rounds:
            # si es la R1 de la temporada, usa últimos eventos de la temporada anterior
            y_prev = y - 1
            sch_prev = _schedule(y_prev)
            past_rounds = sch_prev["round"].tolist()
            y = y_prev

        rows_res, rows_qlf = [], []
        for rnd in past_rounds:
            try:
                rows_res.append(_results(y, int(rnd)))
            except Exception:
                continue
            try:
                rows_qlf.append(_qualy(y, int(rnd)))
            except Exception:
                pass

        res = pd.concat(rows_res, ignore_index=True) if rows_res else pd.DataFrame(
            columns=["year","round","eventName","date","driver","team","grid","position","points"]
        )
        qlf = pd.concat(rows_qlf, ignore_index=True) if rows_qlf else pd.DataFrame(
            columns=["year","round","driver","qpos"]
        )

        df = _build_features(res, qlf)

        # Base de candidatos: últimos participantes conocidos
        last_rnd = df["round"].max()
        base = df[df["round"] == last_rnd][["driver","team"]].drop_duplicates().copy()

        # Si nos pasan una lista específica (DRIVERS_2025 del front), filtramos a esos códigos
        if drivers_3letter:
            base = base[base["driver"].isin(drivers_3letter)]

        # Toma la última fila (por driver) para armar el vector de entrada
        rows = []
        for d in base["driver"].unique():
            hist = df[df["driver"] == d].sort_values(["year","round"])
            if hist.empty:
                continue
            last = hist.iloc[-1]
            row = {"driver": d, "team": last["team"]}
            for col in expected_cols:
                row[col] = last.get(col, np.nan)
            rows.append(row)

        Xinf = pd.DataFrame(rows).set_index("driver", drop=False)
        return Xinf
