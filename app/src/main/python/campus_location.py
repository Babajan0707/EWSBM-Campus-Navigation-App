"""Simple data model representing one location on the campus map."""


class CampusLocation:
    """Stores details and map coordinates for a campus landmark."""

    def __init__(
        self,
        location_id,
        name,
        category,
        description,
        x_percent,
        y_percent,
        open_hours="8:00 AM - 5:00 PM",
    ):
        self.id = location_id
        self.name = name
        self.type = category
        self.description = description
        self.x_percent = float(x_percent)
        self.y_percent = float(y_percent)
        self.open_hours = open_hours

        # Keep camelCase aliases for easy compatibility
        self.xPercent = self.x_percent
        self.yPercent = self.y_percent

    def short_label(self):
        """Return a short map-friendly label for displaying near pins."""
        short_names = {
            "main_gate": "Main Gate",
            "canteen": "Canteen",
            "engineering": "Engineering",
            "nursing": "Nursing",
            "puc_diploma": "PUC & Diploma",
            "business": "Business Mgmt",
            "playground": "Playground",
            "parking": "Parking",
            "stationery": "Stationery",
            "trees_one": "Trees 1",
            "trees_two": "Trees 2",
        }
        return short_names.get(self.id, self.name)
