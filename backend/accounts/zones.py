"""Small full-postal-code demo map; not real geographic coverage."""
DEMO_POSTAL_ZONES = {"T9H1A1": 1, "T9H2B2": 1, "T9K3C3": 2, "T9J4D4": 3, "T9K5E5": 4, "T9H6F6": 5}


def resolve_zone(address):
    normalize = lambda value: "".join(value.split()).casefold()
    if normalize(address["city"]) != "fortmcmurray" or normalize(address["province"]) != "alberta":
        return None
    return DEMO_POSTAL_ZONES.get("".join(address["postal_code"].split()).upper())
