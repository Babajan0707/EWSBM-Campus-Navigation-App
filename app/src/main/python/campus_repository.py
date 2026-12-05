"""Campus landmarks, road-only network graph, Dijkstra shortest-path routing, and GPS math."""

import math

from campus_location import CampusLocation


class CampusRepository:
    """Holds all campus locations, road paths, and navigation helper methods."""

    # Approximate GPS bounding box of the campus
    CAMPUS_SOUTH = 13.0960
    CAMPUS_NORTH = 13.1015
    CAMPUS_WEST = 77.5680
    CAMPUS_EAST = 77.5740

    # Approximate real-world size of the campus map in meters
    MAP_WIDTH_METERS = 260.0
    MAP_HEIGHT_METERS = 300.0
    WALK_SPEED_METERS_PER_MIN = 75.0

    # Coordinates are x/y percentages (0 to 100) placed along road edges on campus_map.png
    LOCATIONS = [
        CampusLocation("main_gate", "Main Gate", "Entry", "Main entrance from the main road.", 45.0, 90.0, "Open 24 Hours"),
        CampusLocation("canteen", "Canteen", "Food", "College canteen block.", 79.0, 72.0, "8:00 AM - 4:30 PM"),
        CampusLocation("engineering", "Engineering Block", "Academic", "Engineering department block.", 55.0, 43.0, "8:30 AM - 5:00 PM"),
        CampusLocation("nursing", "Nursing Department", "Academic", "Nursing department block.", 31.0, 43.0, "8:30 AM - 5:00 PM"),
        CampusLocation("puc_diploma", "PUC & Diploma Department", "Academic", "PUC and Diploma department block.", 59.0, 63.0, "8:30 AM - 4:30 PM"),
        CampusLocation("business", "Business Management Department", "Academic", "East-West School of Business Management Department.", 65.0, 22.0, "8:30 AM - 5:00 PM"),
        CampusLocation("playground", "Play Ground", "Open Area", "Open playground area.", 24.0, 24.0, "6:30 AM - 6:30 PM"),
        CampusLocation("parking", "Parking Area", "Utility", "Vehicle parking area.", 64.0, 47.0, "7:30 AM - 6:30 PM"),
        CampusLocation("stationery", "Stationery Shop", "Utility", "Stationery shop near the left internal road.", 17.0, 79.0, "8:30 AM - 4:30 PM"),
        CampusLocation("trees_one", "Trees Area 1", "Open Area", "Green area with trees.", 31.0, 54.0, "Open 24 Hours"),
        CampusLocation("trees_two", "Trees Area 2", "Open Area", "Second green area with trees.", 33.0, 69.0, "Open 24 Hours"),
    ]

    # Each connection lists two location IDs and the road waypoints between them
    RAW_CONNECTIONS = [
        ("main_gate", "canteen", [(45, 90), (45, 83), (50, 76), (58, 72), (69, 72), (79, 72)]),
        ("main_gate", "puc_diploma", [(45, 90), (45, 83), (50, 76), (55, 70), (56, 66), (59, 63)]),
        ("puc_diploma", "canteen", [(59, 63), (56, 66), (58, 72), (69, 72), (79, 72)]),
        ("main_gate", "parking", [(45, 90), (45, 82), (45, 72), (45, 61), (46, 52), (53, 47), (64, 47)]),
        ("parking", "engineering", [(64, 47), (55, 47), (55, 43)]),
        ("engineering", "nursing", [(55, 43), (45, 43), (38, 43), (31, 43)]),
        ("parking", "puc_diploma", [(64, 47), (54, 47), (49, 52), (49, 60), (56, 66), (59, 63)]),
        ("nursing", "playground", [(31, 43), (23, 43), (17, 38), (17, 29), (18, 23), (24, 24)]),
        ("playground", "business", [(24, 24), (38, 24), (50, 24), (58, 24), (65, 22)]),
        ("business", "engineering", [(65, 22), (58, 24), (50, 28), (50, 36), (55, 43)]),
        ("stationery", "main_gate", [(17, 79), (22, 82), (31, 84), (39, 87), (45, 90)]),
        ("stationery", "trees_two", [(17, 79), (23, 78), (30, 73), (33, 69)]),
        ("trees_two", "trees_one", [(33, 69), (35, 63), (35, 58), (31, 54)]),
        ("trees_one", "nursing", [(31, 54), (35, 50), (38, 46), (31, 43)]),
    ]

    _LOCATION_BY_ID = {}
    GRAPH = {}
    ROAD_PATHS = {}

    @classmethod
    def _init_data(cls):
        """Build lookup dictionary and bidirectional road graph once."""
        if cls.GRAPH:
            return

        for loc in cls.LOCATIONS:
            cls._LOCATION_BY_ID[loc.id] = loc

        for start_id, end_id, raw_points in cls.RAW_CONNECTIONS:
            points = [(float(x), float(y)) for x, y in raw_points]
            distance_m = cls._polyline_meters(points)

            if start_id not in cls.GRAPH:
                cls.GRAPH[start_id] = []
            if end_id not in cls.GRAPH:
                cls.GRAPH[end_id] = []

            # Road works in both directions
            cls.GRAPH[start_id].append((end_id, distance_m))
            cls.GRAPH[end_id].append((start_id, distance_m))

            cls.ROAD_PATHS[(start_id, end_id)] = points
            cls.ROAD_PATHS[(end_id, start_id)] = list(reversed(points))

    @classmethod
    def _segment_meters(cls, point_a, point_b):
        """Calculate straight-line distance in meters between two map percentage points."""
        dx = ((point_b[0] - point_a[0]) / 100.0) * cls.MAP_WIDTH_METERS
        dy = ((point_b[1] - point_a[1]) / 100.0) * cls.MAP_HEIGHT_METERS
        return math.hypot(dx, dy)

    @classmethod
    def _polyline_meters(cls, points):
        """Sum distances of all segments in a road path."""
        if len(points) < 2:
            return 0.0
        total = 0.0
        for i in range(len(points) - 1):
            total += cls._segment_meters(points[i], points[i + 1])
        return total

    @classmethod
    def get_locations(cls, include_trees=True, category="All"):
        """Return campus locations, optionally filtered by category."""
        cls._init_data()
        result = []
        for loc in cls.LOCATIONS:
            if not include_trees and loc.id.startswith("trees"):
                continue
            if category != "All" and loc.type != category:
                continue
            result.append(loc)
        return result

    @classmethod
    def get_by_id(cls, location_id):
        """Find a CampusLocation by ID, defaulting to Main Gate if not found."""
        cls._init_data()
        if location_id and location_id in cls._LOCATION_BY_ID:
            return cls._LOCATION_BY_ID[location_id]
        return cls.LOCATIONS[0]

    @classmethod
    def get_location_names(cls):
        """Return names of main campus locations for destination dropdowns."""
        names = []
        for loc in cls.get_locations(include_trees=False):
            names.append(loc.name)
        return names

    @classmethod
    def get_location_names_with_current(cls):
        """Return source dropdown names with Live Current Location first."""
        return ["📍 Current Location (Live)"] + cls.get_location_names()

    @classmethod
    def id_by_name(cls, name):
        """Convert a display name (or partial name) back into a location ID."""
        cls._init_data()
        if not name:
            return "main_gate"
        if "Current Location" in name:
            return "current_location"

        search = name.strip().lower()
        for loc in cls.LOCATIONS:
            if loc.name.lower() == search or loc.id.lower() == search:
                return loc.id
        for loc in cls.LOCATIONS:
            if search in loc.name.lower():
                return loc.id
        return "main_gate"

    @classmethod
    def is_within_campus(cls, lat, lng):
        """Return True if GPS coordinates are inside or right next to the campus bounds."""
        margin = 0.002
        lat_ok = (cls.CAMPUS_SOUTH - margin) <= lat <= (cls.CAMPUS_NORTH + margin)
        lng_ok = (cls.CAMPUS_WEST - margin) <= lng <= (cls.CAMPUS_EAST + margin)
        return lat_ok and lng_ok

    @classmethod
    def map_gps_to_campus_percent(cls, lat, lng):
        """Convert real GPS latitude/longitude into map (x%, y%) coordinates."""
        norm_x = (lng - cls.CAMPUS_WEST) / (cls.CAMPUS_EAST - cls.CAMPUS_WEST)
        norm_y = (cls.CAMPUS_NORTH - lat) / (cls.CAMPUS_NORTH - cls.CAMPUS_SOUTH)

        x_pct = norm_x * 70.0 + 15.0
        y_pct = norm_y * 70.0 + 15.0

        # Clamp inside visible map borders
        x_pct = max(15.0, min(85.0, x_pct))
        y_pct = max(15.0, min(88.0, y_pct))
        return (x_pct, y_pct)

    @classmethod
    def get_nearest_location(cls, x_percent, y_percent):
        """Return the closest main campus location to the given map percentage."""
        candidates = cls.get_locations(include_trees=False)
        nearest_loc = candidates[0]
        smallest_dist_sq = float("inf")

        for loc in candidates:
            dx = loc.x_percent - x_percent
            dy = loc.y_percent - y_percent
            dist_sq = dx * dx + dy * dy
            if dist_sq < smallest_dist_sq:
                smallest_dist_sq = dist_sq
                nearest_loc = loc
        return nearest_loc

    @classmethod
    def find_route(cls, start_id, end_id):
        """Find the shortest-distance campus route using Dijkstra's algorithm.

        Returns a list of location IDs from start_id to end_id.
        """
        cls._init_data()
        if start_id not in cls._LOCATION_BY_ID or end_id not in cls._LOCATION_BY_ID:
            return []
        if start_id == end_id:
            return [start_id]

        # Track shortest known distance and previous node for each location
        distances = {}
        previous = {}
        unvisited = []

        for loc_id in cls._LOCATION_BY_ID:
            distances[loc_id] = float("inf")
            previous[loc_id] = None
            unvisited.append(loc_id)

        distances[start_id] = 0.0

        while unvisited:
            # Pick the unvisited node with the smallest distance
            current = unvisited[0]
            for node in unvisited:
                if distances[node] < distances[current]:
                    current = node

            unvisited.remove(current)

            if distances[current] == float("inf") or current == end_id:
                break

            for neighbor, edge_distance in cls.GRAPH.get(current, []):
                if neighbor in unvisited:
                    new_distance = distances[current] + edge_distance
                    if new_distance < distances[neighbor]:
                        distances[neighbor] = new_distance
                        previous[neighbor] = current

        if previous[end_id] is None:
            return []

        # Reconstruct path backwards from destination to start
        path = []
        step = end_id
        while step is not None:
            path.append(step)
            step = previous[step]
        path.reverse()
        return path

    @classmethod
    def get_route_drawing_points(cls, route):
        """Return road waypoints along the route without duplicate joint points."""
        cls._init_data()
        if not route or len(route) < 2:
            return []

        points = []
        for i in range(len(route) - 1):
            segment = cls.ROAD_PATHS.get((route[i], route[i + 1]), [])
            for pt in segment:
                if not points or points[-1] != pt:
                    points.append(pt)
        return points

    @classmethod
    def interpolate_navigation_points(cls, points, max_step_pct=2.5):
        """Break long road lines into small steps so the live dot glides smoothly."""
        if len(points) < 2:
            return list(points)

        smooth_points = [points[0]]
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(math.ceil(dist / max_step_pct)))
            for s in range(1, steps + 1):
                fraction = float(s) / float(steps)
                nx = x1 + (x2 - x1) * fraction
                ny = y1 + (y2 - y1) * fraction
                smooth_points.append((nx, ny))
        return smooth_points

    @staticmethod
    def _compass_direction(point_a, point_b):
        """Return a simple human-readable direction like 'Head North-East'."""
        dx = point_b[0] - point_a[0]
        dy = point_b[1] - point_a[1]
        if abs(dx) < 0.001 and abs(dy) < 0.001:
            return "Continue straight"

        angle = math.degrees(math.atan2(-dy, dx))
        if -22.5 <= angle < 22.5:
            return "Head East"
        elif 22.5 <= angle < 67.5:
            return "Head North-East"
        elif 67.5 <= angle < 112.5:
            return "Head North"
        elif 112.5 <= angle < 157.5:
            return "Head North-West"
        elif angle >= 157.5 or angle < -157.5:
            return "Head West"
        elif -157.5 <= angle < -112.5:
            return "Head South-West"
        elif -112.5 <= angle < -67.5:
            return "Head South"
        else:
            return "Head South-East"

    @classmethod
    def route_distance_meters(cls, route):
        """Return total walking distance in meters for a route."""
        if not route or len(route) < 2:
            return 0
        points = cls.get_route_drawing_points(route)
        return max(10, int(round(cls._polyline_meters(points))))

    @classmethod
    def route_summary(cls, route):
        """Return a short 2-line summary showing destination, distance, and walk time."""
        if not route:
            return "No route available"
        dest_name = cls.get_by_id(route[-1]).name
        if len(route) == 1:
            return f"Already at {dest_name}"

        meters = cls.route_distance_meters(route)
        minutes = max(1, int(round(meters / cls.WALK_SPEED_METERS_PER_MIN)))
        return f"To {dest_name}\nApprox. {meters} m  |  {minutes} min walk"

    @classmethod
    def build_directions(cls, route):
        """Build numbered turn-by-turn directions with segment distances."""
        cls._init_data()
        if not route:
            return "No route found"
        if len(route) == 1:
            return f"You are already at {cls.get_by_id(route[0]).name}."

        lines = []
        for i in range(len(route) - 1):
            a_id = route[i]
            b_id = route[i + 1]
            a_loc = cls.get_by_id(a_id)
            b_loc = cls.get_by_id(b_id)

            segment = cls.ROAD_PATHS.get((a_id, b_id))
            if not segment:
                segment = [(a_loc.x_percent, a_loc.y_percent), (b_loc.x_percent, b_loc.y_percent)]

            meters = max(10, int(round(cls._polyline_meters(segment))))
            direction = cls._compass_direction(segment[0], segment[-1])
            lines.append(f"{i + 1}. {a_loc.name} → {b_loc.name} ({direction}, ~{meters} m)")

        dest_name = cls.get_by_id(route[-1]).name
        lines.append(f"\nYou have reached {dest_name}.")
        return "\n".join(lines)


CampusRepository._init_data()
