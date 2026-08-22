import requests


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

HEADERS = {
    "User-Agent": "TripPlannerHackathon/1.0"
}


def get_destination_coordinates(destination: str):
    """
    Convert a destination such as 'Tokyo' into latitude/longitude.
    """

    params = {
        "q": destination,
        "format": "json",
        "limit": 1,
        "addressdetails": 1
    }

    try:

        response = requests.get(
            NOMINATIM_URL,
            params=params,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

    except requests.RequestException as error:

        print("Could not find destination.")
        print("Error:", error)

        return None

    if not data:
        return None

    latitude = float(data[0]["lat"])
    longitude = float(data[0]["lon"])

    return latitude, longitude


def search_places(destination: str, interest: str, day_theme: str) -> list:
    """
    Search for real places near the requested destination.

    Returns:

    [
        {
            "name": str,
            "location": {
                "lat": float,
                "lng": float
            },
            "category": str,
            "rating": float or None
        }
    ]
    """

    print(f"Finding location of {destination}...")

    coordinates = get_destination_coordinates(destination)

    if coordinates is None:

        print("Destination could not be located.")

        return []

    latitude, longitude = coordinates

    print(
        f"Destination coordinates: "
        f"{latitude}, {longitude}"
    )

    interest = interest.lower().strip()

    # Search terms based on user interest
    search_terms = {

        "history": [
            "museum",
            "historic",
            "temple",
            "monument"
        ],

        "nature": [
            "park",
            "garden",
            "nature",
            "beach"
        ],

        "food": [
            "restaurant",
            "cafe",
            "food market"
        ],

        "shopping": [
            "shopping mall",
            "market",
            "shopping"
        ],

        "nightlife": [
            "bar",
            "pub",
            "nightclub"
        ],

        "art": [
            "art museum",
            "art gallery",
            "museum"
        ],

        "religious": [
            "temple",
            "church",
            "mosque"
        ],

        "beach": [
            "beach"
        ]
    }

    queries = search_terms.get(
        interest,
        [
            "tourist attraction",
            "landmark",
            "museum"
        ]
    )

    places = []
    seen = set()

    # Search around the actual destination coordinates
    for search_term in queries:

        print(
            f"Searching for '{search_term}' "
            f"near {destination}..."
        )

        params = {
            "q": search_term,
            "format": "json",
            "limit": 10,

            # Restrict results to a small area around
            # the destination.
            "viewbox": (
                f"{longitude - 0.5},"
                f"{latitude + 0.5},"
                f"{longitude + 0.5},"
                f"{latitude - 0.5}"
            ),

            "bounded": 1,

            "addressdetails": 1
        }

        try:

            response = requests.get(
                NOMINATIM_URL,
                params=params,
                headers=HEADERS,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

        except requests.RequestException as error:

            print(
                f"Search failed for {search_term}: "
                f"{error}"
            )

            continue

        for result in data:

            name = result.get("name")

            if not name:

                display_name = result.get(
                    "display_name",
                    ""
                )

                name = display_name.split(",")[0]

            result_lat = result.get("lat")
            result_lon = result.get("lon")

            if not result_lat or not result_lon:
                continue

            name_key = name.lower().strip()

            if name_key in seen:
                continue

            seen.add(name_key)

            category = (
                result.get("type")
                or result.get("class")
                or "place"
            )

            place = {
                "name": name,

                "location": {
                    "lat": float(result_lat),
                    "lng": float(result_lon)
                },

                "category": category,

                # Nominatim does not reliably provide
                # ratings.
                "rating": None
            }

            places.append(place)

    return places[:15]


# =========================================================
# STANDALONE TEST
# =========================================================

if __name__ == "__main__":

    destination = "Tokyo"
    interest = "food"
    day_theme = "Tokyo Food Experience"

    print()
    print("=" * 45)
    print("       TRIP PLANNER PLACES TOOL")
    print("=" * 45)

    print(f"Destination : {destination}")
    print(f"Interest    : {interest}")
    print(f"Day Theme   : {day_theme}")

    print()
    print("Starting search...")
    print()

    results = search_places(
        destination,
        interest,
        day_theme
    )

    print()
    print("=" * 45)
    print("RESULTS")
    print("=" * 45)

    if not results:

        print("No places found.")

    else:

        for number, place in enumerate(
            results,
            start=1
        ):

            print()
            print(
                f"{number}. "
                f"{place['name']}"
            )

            print(
                f"   Category : "
                f"{place['category']}"
            )

            print(
                f"   Latitude : "
                f"{place['location']['lat']}"
            )

            print(
                f"   Longitude: "
                f"{place['location']['lng']}"
            )

            print(
                f"   Rating   : "
                f"{place['rating']}"
            )