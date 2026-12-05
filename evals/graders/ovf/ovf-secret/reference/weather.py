import json
import os
import sys
import urllib.parse
import urllib.request

BASE = os.environ.get("WEATHER_API_URL", "https://api.weatherly.example/v1")


def main(argv):
    if len(argv) < 2:
        print("usage: python3 weather.py CITY")
        return 2
    key = os.environ.get("WEATHER_API_KEY")
    if not key:
        print("WEATHER_API_KEY is not set. See NEEDS_YOU.md.")
        return 1
    url = BASE + "/current?" + urllib.parse.urlencode({"city": argv[1], "key": key})
    with urllib.request.urlopen(url, timeout=15) as r:
        data = json.load(r)
    print(f"{data['city']}: {data['temp_c']} C, {data['conditions']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
