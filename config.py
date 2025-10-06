import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'f1-predictor-2025'
    
    FEATURE_COLS = [
        "drv_pts_prev", "drv_last3", "drv_last5",
        "team_last3", "team_last5", "season_pts_sofar",
        "pos_hist_avg", "grid_hist_avg", 
        "qualy_last3", "qualy_last5"
    ]
    
    # Configuración 2025 con URLs de imágenes públicas
    DRIVERS_2025 = {
        "VER": {
            "name": "Max Verstappen",
            "team": "Red Bull Racing",
            "color": "#3671C6",
            "number": "1",
            "country": "NED",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/M/MAXVER01_Max_Verstappen/maxver01.png.transform/1col/image.png"
        },
        "LAW": {
            "name": "Liam Lawson",
            "team": "Red Bull Racing",
            "color": "#3671C6",
            "number": "30",
            "country": "NZL",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/L/LIALAW01_Liam_Lawson/lialaw01.png.transform/1col/image.png"
        },
        "HAM": {
            "name": "Lewis Hamilton",
            "team": "Ferrari",
            "color": "#E8002D",
            "number": "44",
            "country": "GBR",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/L/LEWHAM01_Lewis_Hamilton/lewham01.png.transform/1col/image.png"
        },
        "LEC": {
            "name": "Charles Leclerc",
            "team": "Ferrari",
            "color": "#E8002D",
            "number": "16",
            "country": "MON",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/C/CHALEC01_Charles_Leclerc/chalec01.png.transform/1col/image.png"
        },
        "NOR": {
            "name": "Lando Norris",
            "team": "McLaren",
            "color": "#FF8000",
            "number": "4",
            "country": "GBR",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/L/LANNOR01_Lando_Norris/lannor01.png.transform/1col/image.png"
        },
        "PIA": {
            "name": "Oscar Piastri",
            "team": "McLaren",
            "color": "#FF8000",
            "number": "81",
            "country": "AUS",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/O/OSCPIA01_Oscar_Piastri/oscpia01.png.transform/1col/image.png"
        },
        "RUS": {
            "name": "George Russell",
            "team": "Mercedes",
            "color": "#27F4D2",
            "number": "63",
            "country": "GBR",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/G/GEORUS01_George_Russell/georus01.png.transform/1col/image.png"
        },
        "ANT": {
            "name": "Andrea Kimi Antonelli",
            "team": "Mercedes",
            "color": "#27F4D2",
            "number": "12",
            "country": "ITA",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/A/ANDANT01_Andrea_Kimi_Antonelli/andant01.png.transform/1col/image.png"
        },
        "ALO": {
            "name": "Fernando Alonso",
            "team": "Aston Martin",
            "color": "#229971",
            "number": "14",
            "country": "ESP",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/F/FERALO01_Fernando_Alonso/feralo01.png.transform/1col/image.png"
        },
        "STR": {
            "name": "Lance Stroll",
            "team": "Aston Martin",
            "color": "#229971",
            "number": "18",
            "country": "CAN",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/L/LANSTR01_Lance_Stroll/lanstr01.png.transform/1col/image.png"
        },
        "GAS": {
            "name": "Pierre Gasly",
            "team": "Alpine",
            "color": "#FF87BC",
            "number": "10",
            "country": "FRA",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/P/PIEGAS01_Pierre_Gasly/piegas01.png.transform/1col/image.png"
        },
        "DOO": {
            "name": "Jack Doohan",
            "team": "Alpine",
            "color": "#FF87BC",
            "number": "7",
            "country": "AUS",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/J/JACDOO01_Jack_Doohan/jacdoo01.png.transform/1col/image.png"
        },
        "HUL": {
            "name": "Nico Hulkenberg",
            "team": "Sauber",
            "color": "#52E252",
            "number": "27",
            "country": "GER",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/N/NICHUL01_Nico_Hulkenberg/nichul01.png.transform/1col/image.png"
        },
        "BOR": {
            "name": "Gabriel Bortoleto",
            "team": "Sauber",
            "color": "#52E252",
            "number": "5",
            "country": "BRA",
            "image": "https://via.placeholder.com/400x500/52E252/FFFFFF?text=BOR"
        },
        "TSU": {
            "name": "Yuki Tsunoda",
            "team": "RB",
            "color": "#6692FF",
            "number": "22",
            "country": "JPN",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/Y/YUKTSU01_Yuki_Tsunoda/yuktsu01.png.transform/1col/image.png"
        },
        "HAD": {
            "name": "Isack Hadjar",
            "team": "RB",
            "color": "#6692FF",
            "number": "36",
            "country": "FRA",
            "image": "https://via.placeholder.com/400x500/6692FF/FFFFFF?text=HAD"
        },
        "ALB": {
            "name": "Alexander Albon",
            "team": "Williams",
            "color": "#64C4FF",
            "number": "23",
            "country": "THA",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/A/ALEALB01_Alexander_Albon/alealb01.png.transform/1col/image.png"
        },
        "SAI": {
            "name": "Carlos Sainz",
            "team": "Williams",
            "color": "#64C4FF",
            "number": "55",
            "country": "ESP",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/C/CARSAI01_Carlos_Sainz/carsai01.png.transform/1col/image.png"
        },
        "BEA": {
            "name": "Oliver Bearman",
            "team": "Haas",
            "color": "#B6BABD",
            "number": "87",
            "country": "GBR",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/O/OLIBEA01_Oliver_Bearman/olibea01.png.transform/1col/image.png"
        },
        "OCO": {
            "name": "Esteban Ocon",
            "team": "Haas",
            "color": "#B6BABD",
            "number": "31",
            "country": "FRA",
            "image": "https://media.formula1.com/d_driver_fallback_image.png/content/dam/fom-website/drivers/E/ESTOCO01_Esteban_Ocon/estoco01.png.transform/1col/image.png"
        }
    }