"""Unit tests for the beginner-friendly Python modules in app/src/main/python."""

import sys
import unittest
from pathlib import Path

PYTHON_SRC = Path(__file__).resolve().parent.parent / "app" / "src" / "main" / "python"
if str(PYTHON_SRC) not in sys.path:
    sys.path.insert(0, str(PYTHON_SRC))

from app_data_manager import AppDataManager, DEFAULT_SECTIONS, WEEKDAYS  # noqa: E402
from campus_repository import CampusRepository  # noqa: E402


class MockEditor:
    def __init__(self, store):
        self._store = store

    def putBoolean(self, key, value):  # noqa: N802
        self._store[key] = bool(value)
        return self

    def putString(self, key, value):  # noqa: N802
        self._store[key] = str(value)
        return self

    def apply(self):
        pass


class MockSharedPreferences:
    def __init__(self):
        self._store = {}

    def getBoolean(self, key, default):  # noqa: N802
        return bool(self._store.get(key, default))

    def getString(self, key, default):  # noqa: N802
        return self._store.get(key, default)

    def edit(self):
        return MockEditor(self._store)


class MockContext:
    def __init__(self):
        self._prefs = MockSharedPreferences()

    def getSharedPreferences(self, _name, _mode):  # noqa: N802
        return self._prefs


class TestCampusRepository(unittest.TestCase):
    def test_locations_categories_and_labels(self):
        all_locs = CampusRepository.get_locations(include_trees=True)
        self.assertEqual(len(all_locs), 11)

        academic = CampusRepository.get_locations(include_trees=False, category="Academic")
        self.assertEqual(len(academic), 4)
        self.assertEqual(CampusRepository.get_by_id("engineering").short_label(), "Engineering")

        visible = CampusRepository.get_location_names()
        self.assertEqual(len(visible), 9)
        self.assertNotIn("Trees Area 1", visible)

    def test_dijkstra_routing_and_directions(self):
        route = CampusRepository.find_route("stationery", "nursing")
        self.assertEqual(route, ["stationery", "trees_two", "trees_one", "nursing"])

        pts = CampusRepository.get_route_drawing_points(route)
        smooth = CampusRepository.interpolate_navigation_points(pts)
        self.assertGreater(len(smooth), len(pts))

        summary = CampusRepository.route_summary(route)
        self.assertIn("Nursing Department", summary)
        directions = CampusRepository.build_directions(route)
        self.assertIn("You have reached Nursing Department.", directions)

    def test_gps_mapping_and_nearest(self):
        self.assertTrue(CampusRepository.is_within_campus(13.0970, 77.5710))
        self.assertFalse(CampusRepository.is_within_campus(37.4219, -122.0840))
        x_pct, y_pct = CampusRepository.map_gps_to_campus_percent(13.0970, 77.5710)
        self.assertTrue(15.0 <= x_pct <= 85.0)
        self.assertTrue(15.0 <= y_pct <= 88.0)
        nearest = CampusRepository.get_nearest_location(55.0, 43.0)
        self.assertEqual(nearest.id, "engineering")


class TestAppDataManager(unittest.TestCase):
    def setUp(self):
        self.ctx = MockContext()

    def test_admin_pin_and_language(self):
        self.assertFalse(AppDataManager.is_admin(self.ctx))
        self.assertTrue(AppDataManager.verify_admin_pin("2580"))
        self.assertFalse(AppDataManager.verify_admin_pin("9999"))

        AppDataManager.set_admin(self.ctx, True)
        self.assertTrue(AppDataManager.is_admin(self.ctx))
        AppDataManager.set_language(self.ctx, "kn")
        self.assertEqual(AppDataManager.get_language(self.ctx), "kn")

    def test_favorites_recents_and_live_position(self):
        saved = AppDataManager.toggle_favorite(self.ctx, "canteen")
        self.assertTrue(saved)
        self.assertTrue(AppDataManager.is_favorite(self.ctx, "canteen"))
        AppDataManager.toggle_favorite(self.ctx, "canteen")
        self.assertFalse(AppDataManager.is_favorite(self.ctx, "canteen"))

        AppDataManager.record_recent_destination(self.ctx, "engineering")
        AppDataManager.record_recent_destination(self.ctx, "business")
        self.assertEqual(AppDataManager.get_recent_destinations(self.ctx), ["business", "engineering"])

        AppDataManager.save_live_position(self.ctx, 79.0, 72.0, "canteen", "Canteen")
        self.assertEqual(AppDataManager.get_live_position(self.ctx), (79.0, 72.0, "canteen", "Canteen"))

    def test_crud_and_reset(self):
        for key in DEFAULT_SECTIONS:
            items = AppDataManager.get_section_data(self.ctx, key)
            self.assertGreater(len(items), 0)

        AppDataManager.add_item(self.ctx, "events", {"title": "Python Expo", "line1": "Main Hall", "line2": "10 AM"})
        items = AppDataManager.get_section_data(self.ctx, "events")
        self.assertEqual(items[-1]["title"], "Python Expo")

        idx = len(items) - 1
        AppDataManager.update_item(self.ctx, "events", idx, {"title": "Updated Expo", "line1": "Lab", "line2": "11 AM"})
        self.assertEqual(AppDataManager.get_section_data(self.ctx, "events")[idx]["title"], "Updated Expo")

        AppDataManager.delete_item(self.ctx, "events", idx)
        self.assertEqual(len(AppDataManager.get_section_data(self.ctx, "events")), len(DEFAULT_SECTIONS["events"]))

        AppDataManager.add_item(self.ctx, "events", {"title": "Temp Event", "line1": "Hall", "line2": "1 PM"})
        AppDataManager.reset_section(self.ctx, "events")
        self.assertEqual(len(AppDataManager.get_section_data(self.ctx, "events")), len(DEFAULT_SECTIONS["events"]))

    def test_day_based_timetable_and_announcements(self):
        for day in WEEKDAYS:
            day_classes = AppDataManager.get_items_for_day(self.ctx, "timetable", day)
            self.assertGreater(len(day_classes), 0, f"Missing timetable entries for {day}")

        monday_notices = AppDataManager.get_items_for_day(self.ctx, "announcements", "Monday")
        self.assertTrue(any(item["day"] == "Monday" for _idx, item in monday_notices))
        self.assertTrue(any(item["day"] == "All" for _idx, item in monday_notices))

        # Verify legacy timetable data without 'day' auto-upgrades cleanly
        AppDataManager.save_section_data(self.ctx, "timetable", [{"title": "9:00 AM", "line1": "Old", "line2": "R1"}])
        upgraded = AppDataManager.get_section_data(self.ctx, "timetable")
        self.assertEqual(len(upgraded), len(DEFAULT_SECTIONS["timetable"]))
        self.assertTrue(all("day" in entry for entry in upgraded))


if __name__ == "__main__":
    unittest.main()
