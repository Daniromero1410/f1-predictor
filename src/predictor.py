# src/predictor.py
import os, json
import numpy as np
import pandas as pd
from joblib import load
from tensorflow import keras

class F1Predictor:
    def __init__(self, config):
        self.config = config
        self.model = None
        self.imputer = None
        self.scaler = None
        self.temperature = 1.0
        self.expected_features = None  # columnas/orden que espera el preprocesamiento

    def load_models(self):
        self.model   = keras.models.load_model("models/best_dl_model.h5", compile=False)
        self.imputer = load("models/best_dl_imputer.joblib")
        self.scaler  = load("models/best_dl_scaler.joblib")

        # Descubre nombres de features desde artefactos o config
        self.expected_features = self._discover_expected_features()

        # Temperatura (opcional)
        temp_path = "models/best_dl_temperature.json"
        if os.path.exists(temp_path):
            with open(temp_path, "r") as f:
                self.temperature = json.load(f).get("temperature", 1.0)

        print("✓ Modelos cargados correctamente")
        print(f"✓ expected_features ({len(self.expected_features)}): {self.expected_features}")
        return True

    def _discover_expected_features(self):
        for obj in (self.imputer, self.scaler, self.model):
            names = getattr(obj, "feature_names_in_", None)
            if names is not None:
                return list(names)
        feats = self.config.get("FEATURE_COLS", [])
        if feats:
            return list(feats)
        raise RuntimeError(
            "No pude determinar las columnas esperadas. "
            "Entrena imputer/scaler con DataFrame (feature_names_in_) o define FEATURE_COLS."
        )

    def _align_features(self, X_df: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(X_df, pd.DataFrame):
            X_df = pd.DataFrame(X_df)
        df = X_df.copy()

        # Asegura faltantes, elimina extras y reordena
        for col in self.expected_features:
            if col not in df.columns:
                df[col] = np.nan
        df = df[self.expected_features]

        # Convierte a numérico
        for c in self.expected_features:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        return df

    def group_softmax(self, logits):
        t = float(self.temperature) if self.temperature else 1.0
        scaled = logits / t
        scaled -= np.max(scaled)          # estabilidad numérica
        expv = np.exp(scaled)
        return expv / expv.sum()

    def predict(self, features_df: pd.DataFrame):
        if self.model is None:
            raise ValueError("Modelo no cargado")

        # Drivers desde columna 'driver' o índice
        if "driver" in features_df.columns:
            drivers = features_df["driver"].astype(str).tolist()
            X_raw = features_df.drop(columns=["driver"])
        else:
            drivers = features_df.index.astype(str).tolist()
            X_raw = features_df

        X = self._align_features(X_raw)
        X_imp = self.imputer.transform(X)
        X_scl = self.scaler.transform(X_imp)

        logits = self.model.predict(X_scl, verbose=0).reshape(-1)
        if len(logits) != len(drivers):
            raise ValueError(f"Desfase filas: logits={len(logits)} vs drivers={len(drivers)}")

        probs = self.group_softmax(logits)

        # Formato de salida esperado por tu front
        results = []
        for drv, prob in zip(drivers, probs):
            info = self.config["DRIVERS_2025"].get(drv, {
                "name": drv, "team": "Unknown", "color": "#FFFFFF",
                "number": "0", "country": "INT",
                "image": f"https://via.placeholder.com/200x200/333333/FFFFFF?text={drv}"
            })
            results.append({
                "code": drv,
                "name": info["name"],
                "team": info["team"],
                "color": info["color"],
                "number": info["number"],
                "country": info["country"],
                "image": info["image"],
                "probability": float(prob * 100.0)
            })

        results.sort(key=lambda x: x["probability"], reverse=True)
        for i, r in enumerate(results, 1):
            r["position"] = i
        return results
