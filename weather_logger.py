import csv
import json
import os
import ssl
import urllib.error
import urllib.request

def c_to_f_converter(celsius: float) -> float:
    return celsius * 9 / 5 + 32

ssl_context = ssl.create_default_context()
if not ssl_context.get_ca_certs() and os.path.exists("/etc/ssl/cert.pem"):
    ssl_context.load_verify_locations("/etc/ssl/cert.pem")

try:
    with urllib.request.urlopen(
        "https://api.open-meteo.com/v1/forecast?latitude=40.7128&longitude=-74.0060&current_weather=true&timezone=auto",
        context=ssl_context,
    ) as response:
        weather_data = json.loads(response.read().decode())
    time = weather_data["current_weather"]["time"]
    temperature = weather_data["current_weather"]["temperature"]
except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as error:
    print("Network or API error:", error)
    raise SystemExit(1)

temp_f = c_to_f_converter(temperature)

print("Time:", time)
print("Temperature:", temp_f, "degrees Fahrenheit")

hour = int(time[11:13])
if temp_f < 50:
    print("Suggested gear pack: cold-weather pack")
elif hour < 6 or hour >= 19:
    print("Suggested gear pack: night pack")
else:
    print("Suggested gear pack: daytime pack")

log_path = os.path.join(os.path.dirname(__file__), "weather_log.csv")
file_exists = os.path.exists(log_path)
with open(log_path, "a", newline="") as csv_file:
    writer = csv.writer(csv_file)
    if not file_exists:
        writer.writerow(["time", "degrees_f"])
    writer.writerow([time, temp_f])
