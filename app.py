# app.py
from flask import Flask, render_template, jsonify
import requests, json, pandas as pd
from datetime import datetime, timezone
from config import API_KEY, WINDY_POINT_KEY, WINDY_MAP_KEY, SURF_SPOTS

app = Flask(__name__)

def fetch_surf_data(lat, lng):
    url = 'https://api.stormglass.io/v2/weather/point'
    params = {
        'lat': lat, 'lng': lng,
        'params': 'waveHeight,wavePeriod,windSpeed,windDirection,swellHeight,waterTemperature',
        'start': datetime.now(timezone.utc).isoformat()
    }
    headers = {'Authorization': API_KEY}
    response = requests.get(url, params=params, headers=headers)
    return response.json()

def fetch_tide_data(lat, lng):
    url = 'https://api.stormglass.io/v2/tide/extremes/point'
    params = {'lat': lat, 'lng': lng,
              'start': datetime.now(timezone.utc).isoformat()}
    headers = {'Authorization': API_KEY}
    response = requests.get(url, params=params, headers=headers)
    return response.json()

@app.route('/')
def index():
    return render_template(
        'index.html',
        spots=SURF_SPOTS,
        windy_map_key=WINDY_MAP_KEY      # ← pass key to template
    )

@app.route('/api/surf/<spot_name>')
def surf_data(spot_name):
    spot = next((s for s in SURF_SPOTS if s['name'] == spot_name), None)
    if not spot:
        return jsonify({'error': 'Spot not found'}), 404
    data = fetch_surf_data(spot['lat'], spot['lng'])
    return jsonify(data)

@app.route('/api/tides/<spot_name>')
def tide_data(spot_name):
    spot = next((s for s in SURF_SPOTS if s['name'] == spot_name), None)
    if not spot:
        return jsonify({'error': 'Spot not found'}), 404
    data = fetch_tide_data(spot['lat'], spot['lng'])
    return jsonify(data)

@app.route('/api/export/<spot_name>')
def export_csv(spot_name):
    spot = next((s for s in SURF_SPOTS if s['name'] == spot_name), None)
    if not spot:
        return jsonify({'error': 'Spot not found'}), 404
    data = fetch_surf_data(spot['lat'], spot['lng'])
    rows = []
    for hour in data['hours']:
        row = {'time': hour['time']}
        for k, v in hour.items():
            if isinstance(v, dict):
                row[k] = v.get('sg') or v.get('noaa')
        rows.append(row)
    df = pd.DataFrame(rows)
    filename = f"{spot_name.replace(' ', '_')}_surf_data.csv"
    df.to_csv(f'static/{filename}', index=False)
    return jsonify({'file': f'/static/{filename}'})

@app.route('/api/windy/<spot_name>')
def windy_data(spot_name):
    spot = next((s for s in SURF_SPOTS if s['name'] == spot_name), None)
    if not spot:
        return jsonify({'error': 'Spot not found'}), 404

    url = "https://api.windy.com/api/point-forecast/v2"

    body = {
        "lat": spot['lat'],
        "lon": spot['lng'],
        "model": "gfs",                     # Free model — good global coverage
        "parameters": [
            "wind",                          # Wind speed
            "windGust",                      # Wind gust speed
            "waves",                         # Wave height
            "swell1",                        # Primary swell height
            "swell1Period",                  # Primary swell period
            "swell1Direction",               # Primary swell direction
            "swell2",                        # Secondary swell
            "swell2Direction",               # Secondary swell direction
            "windWaves",                     # Wind wave height
            "windWaveDirection",             # Wind wave direction
        ],
        "levels": ["surface"],
        "key": WINDY_POINT_KEY
    }

    response = requests.post(url, json=body)
    return jsonify(response.json())

if __name__ == '__main__':
    app.run(debug=True)
