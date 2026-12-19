import requests

SCHEME_CODES = {
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

for code, expected_name in SCHEME_CODES.items():
    print("\n" + "=" * 60)
    print("Expected:", expected_name)
    print("Scheme Code:", code)

    try:
        url = f"https://api.mfapi.in/mf/{code}"
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        result = response.json()
        meta = result.get("meta", {})

        print("Actual Fund House:", meta.get("fund_house"))
        print("Actual Scheme Name:", meta.get("scheme_name"))
        print("Returned Scheme Code:", meta.get("scheme_code"))

    except Exception as e:
        print("ERROR:", e)