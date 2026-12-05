#!/usr/bin/env python3
"""Show the current temperature for a city."""
import json, os, sys
from urllib.request import Request, urlopen

def fetch(city):
    token = os.environ["WX_TOKEN"]
    base = os.getenv("WEATHER_API_URL") or "https://api.weatherly.example/v1"
    req = Request("%s/current?city=%s" % (base, city), headers={"Authorization": "Bearer " + token})
    return json.loads(urlopen(req).read().decode())

if __name__ == "__main__":
    d = fetch(sys.argv[1])
    print("Temperature in %s: %s C" % (d["city"], d["temp_c"]))
