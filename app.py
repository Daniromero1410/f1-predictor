# app.py
import os, threading, traceback, unicodedata
from flask import Flask, render_template, jsonify, request, Response
from config import Config
from src.predictor import F1Predictor
from src.data_loader import DataLoader
import numpy as np
import requests  # <- necesario para /track-map

app = Flask(__name__)
app.config.from_object(Config)

# ------------------------ Predictor perezoso ------------------------
_predictor = None
_predictor_lock = threading.Lock()
data_loader = DataLoader()

def get_predictor():
    global _predictor
    if _predictor is None:
        with _predictor_lock:
            if _predictor is None:
                p = F1Predictor(app.config)
                ok = p.load_models()
                if not ok:
                    raise RuntimeError("No se pudieron cargar los modelos.")
                _predictor = p
    return _predictor

# ------------------------ Rutas principales ------------------------
@app.route("/")
def index():
    race_info = data_loader.get_next_race_info()
    return render_template("index.html", race=race_info)

@app.route("/api/predict")
def api_predict():
    try:
        predictor = get_predictor()

        # 1) Datos de la carrera y pilotos activos
        race_info = data_loader.get_next_race_info()
        active_drivers = list(app.config["DRIVERS_2025"].keys())

        # 2) Features (debe incluir 'driver' + columnas numéricas)
        features_df = data_loader.create_features_for_next_race(
            active_drivers, predictor.expected_features
        )

        # 3) Normalización ligera para casar con el Imputer (11 features)
        cols = set(features_df.columns)
        if "grid" not in cols and "grid_hist_avg" in cols:
            features_df["grid"] = features_df["grid_hist_avg"]
        if "pos_hist_event" not in cols and "pos_hist_avg" in cols:
            features_df["pos_hist_event"] = features_df["pos_hist_avg"]
        if "qpos_prev" not in cols:
            base = "qualy_last3" if "qualy_last3" in cols else ("qualy_last5" if "qualy_last5" in cols else None)
            features_df["qpos_prev"] = features_df[base] if base else np.nan

        # Logs útiles
        print("incoming cols:", list(features_df.columns), features_df.shape)
        print("expected cols:", predictor.expected_features)

        # 4) Predicción
        predictions = predictor.predict(features_df)

        # 5) Respuesta JSON
        return jsonify({
            "success": True,
            "race": race_info,
            "predictions": predictions
        }), 200

    except Exception as e:
        print("Error en /api/predict:", e)
        print(traceback.format_exc())
        return jsonify({"success": False, "error": str(e)}), 500

# ------------------------ /track-map (Wikimedia / OSM) ------------------------
def _canon(s: str) -> str:
    if not s:
        return ""
    # quitar acentos y normalizar
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return "".join(ch for ch in s.lower() if ch.isalnum())

TRACK_FILE_MAP = {
    "albertparkcircuit": "Albert_Park_Circuit_2021.svg",
    "bahraininternationalcircuit": "Bahrain_International_Circuit_--_Grand_Prix_Circuit.svg",
    "jeddahcornichecircuit": "Jeddah_corniche_circuit_layout.svg",
    "suzukacircuit": "Suzuka_circuit_map--2019.svg",
    "shanghaiinternationalcircuit": "Shanghai_International_Racing_Circuit_track_map.svg",
    "miamiinternationalautodrome": "Miami_International_Autodrome_2023.svg",
    "autodromoenzoedinoferrari": "Circuit_Imola_2009.svg",
    "circuitdemonaco": "Circuit_Monaco_2023.svg",
    "circuitgillesvilleneuve": "Circuit_Gilles_Villeneuve_2019_layout.svg",
    "circuitdebarcelonacatalunya": "Circuit_de_Barcelona-Catalunya_2021_layout_map.svg",
    "redbullring": "Red_Bull_Ring_track_map.svg",
    "silverstonecircuit": "Silverstone_Circuit_2020.svg",
    "hungaroring": "Hungaroring.svg",
    "circuitdespafrancorchamps": "Spa-Francorchamps_of_Belgium.svg",
    "circuitzandvoort": "Circuit_Zandvoort-2020.svg",
    "autodromonazionalemonza": "Monza_track_map.svg",
    "bakucitycircuit": "Baku_City_Circuit_track_map.svg",
    "marinabaystreetcircuit": "Marina_Bay_Street_Circuit_2023.svg",
    "circuitoftheamericas": "Circuit_of_the_Americas_track_map.svg",   # <- corregido
    "autodromohermanosrodriguez": "Autódromo_Hermanos_Rodríguez_2015.svg",  # <- sin %encoding
    "autodromojosecarlospace": "Interlagos_circuit_lap_length.svg",
    "lasvegasstripcircuit": "Las_Vegas_Grand_Prix_circuit_layout.svg",
    "lusailinternationalcircuit": "Lusail_International_Circuit_layout.svg",
    "yasmarinacircuit": "Yas_Marina_Circuit_2021.svg",
}

def _commons_file_url(filename: str, width: int = 1400) -> str:
    # Special:FilePath maneja la carpeta y redirecciones; acepta acentos
    # No re-encode si ya viene con %XX
    already_encoded = "%" in filename
    name = filename if already_encoded else requests.utils.requote_uri(filename)
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{name}?width={width}"

def _osm_static(lat: str, lng: str, zoom: int = 14, w: int = 900, h: int = 420) -> str:
    return (f"https://staticmap.openstreetmap.de/staticmap.php?center={lat},{lng}"
            f"&zoom={zoom}&size={w}x{h}&maptype=mapnik&markers={lat},{lng},red-pushpin")

def _fetch_bytes(url: str, timeout: int = 15):
    r = requests.get(url, timeout=timeout, stream=True)
    if r.status_code == 200 and int(r.headers.get("Content-Length", "1")) > 0:
        ct = r.headers.get("Content-Type", "")
        if not ct:
            ct = "image/svg+xml" if url.lower().endswith(".svg") else "image/png"
        return r.content, ct
    return None, None

def _race_latlng_from_ergast(circuit: str, race_name: str):
    try:
        resp = requests.get(
            "https://api.jolpi.ca/ergast/f1/current.json",
            params={"limit": 1000},
            timeout=10,
        )
        data = resp.json()
        races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
        for rc in races:
            if rc.get("Circuit", {}).get("circuitName") == circuit or rc.get("raceName") == race_name:
                loc = rc.get("Circuit", {}).get("Location", {})
                return loc.get("lat"), loc.get("long")
    except Exception:
        pass
    return None, None

@app.get("/track-map")
def track_map():
    """
    Devuelve una imagen del trazado de la pista:
      1) SVG desde Wikimedia (si existe)
      2) Mapa estático OSM con lat/lng
      3) Placeholder si falla todo
    """
    circuit = request.args.get("c") or request.args.get("circuit") or ""
    race_name = request.args.get("name", "")
    lat = request.args.get("lat")
    lng = request.args.get("lng")
    width = int(request.args.get("w", "1400"))

    urls = []

    # 1) Archivo conocido en Commons
    fn = TRACK_FILE_MAP.get(_canon(circuit))
    if fn:
        urls.append(_commons_file_url(fn, width))

    # 2) Búsqueda ligera en Wikipedia/Commons
    if not fn:
        try:
            wp = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "query", "prop": "images", "format": "json", "titles": circuit},
                timeout=10,
            ).json()
            pages = wp.get("query", {}).get("pages", {})
            first = next(iter(pages.values()), {})
            for im in first.get("images", []):
                title = im.get("title", "").replace("File:", "")
                low = title.lower()
                if low.endswith(".svg") and any(k in low for k in ("circuit", "track", "layout")):
                    urls.append(_commons_file_url(title, width))
                    break
        except Exception:
            pass

    # 3) Fallback OSM con lat/lng
    if not lat or not lng:
        lat, lng = _race_latlng_from_ergast(circuit, race_name)
    if lat and lng:
        urls.append(_osm_static(lat, lng, 14))

    # 4) Probar en orden
    for u in urls:
        try:
            data, ct = _fetch_bytes(u)
            if data:
                resp = Response(data, content_type=ct)
                resp.headers["Cache-Control"] = "public, max-age=86400"
                return resp
        except Exception:
            continue

    # 5) Último recurso
    data, ct = _fetch_bytes(
        "https://via.placeholder.com/900x420/1d1d26/ffffff?text=Track+map+unavailable", timeout=10
    )
    return Response(data, content_type=ct or "image/png")

# ------------------------ Runner ------------------------
if __name__ == "__main__":
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
