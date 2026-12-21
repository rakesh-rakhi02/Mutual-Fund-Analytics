import requests

SEARCH_TERMS = [
    "SBI Large Cap Fund",
    "Axis Large Cap Fund",
    "Kotak Large Cap Fund"
]

for term in SEARCH_TERMS:
    print("\n" + "=" * 70)
    print("SEARCH:", term)

    try:
        url = "https://api.mfapi.in/mf/search"
        response = requests.get(
            url,
            params={"q": term},
            timeout=20
        )
        response.raise_for_status()

        results = response.json()

        for item in results:
            print(
                "Code:", item["schemeCode"],
                "| Name:", item["schemeName"]
            )

        if not results:
            print("No matches found.")

    except Exception as e:
        print("ERROR:", e)