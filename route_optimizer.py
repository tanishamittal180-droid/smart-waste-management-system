import math

def calculate_distance(lat1, lon1, lat2, lon2):

    return math.sqrt(
        (lat2 - lat1) ** 2 +
        (lon2 - lon1) ** 2
    )


def optimize_route(full_bins):

    if len(full_bins) == 0:
        return []

    route = []

    current = full_bins[0]

    route.append(current)

    remaining = full_bins[1:]

    while remaining:

        nearest = min(
            remaining,
            key=lambda x: calculate_distance(
                current["lat"],
                current["lon"],
                x["lat"],
                x["lon"]
            )
        )

        route.append(nearest)

        remaining.remove(nearest)

        current = nearest

    return route
def route_distance(route):
    
    total = 0

    for i in range(
        len(route)-1
    ):

        total += calculate_distance(
            route[i]["lat"],
            route[i]["lon"],
            route[i+1]["lat"],
            route[i+1]["lon"]
        )

    return round(total, 4)