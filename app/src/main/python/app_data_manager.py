"""Manages persistent app data, day-wise timetable, announcements, Admin PIN, and GPS state."""

import datetime
import json

PREF_NAME = "EWSBM_App_Data_V2"
ADMIN_KEY = "is_admin_logged_in"
LANG_KEY = "selected_language"
FAVORITES_KEY = "favorite_location_ids"
RECENTS_KEY = "recent_location_ids"
LIVE_POS_KEY = "last_live_position"
DEFAULT_PIN = "2580"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
SHORT_DAY_MAP = {
    "Mon": "Monday",
    "Tue": "Tuesday",
    "Wed": "Wednesday",
    "Thu": "Thursday",
    "Fri": "Friday",
    "Sat": "Saturday",
    "Sun": "Sunday",
}


def make_item(title, line1="", line2="", day="", category=""):
    """Create a standard campus card dictionary with optional day and category."""
    item = {"title": title, "line1": line1, "line2": line2}
    if day:
        item["day"] = day
    if category:
        item["category"] = category
    return item


def get_today_name():
    """Return today's full weekday name (e.g., 'Monday')."""
    return datetime.datetime.now().strftime("%A")


DEFAULT_SECTIONS = {
    "timetable": [
        # Monday
        make_item("9:00 AM - 10:00 AM", "Mobile Application Development (Prof. Mohan Kumar N.S)", "Room: BCA-102", day="Monday"),
        make_item("10:00 AM - 11:00 AM", "Software Testing (Prof. Shweta Vijayanand)", "Room: BCA-102", day="Monday"),
        make_item("11:15 AM - 12:15 PM", "Electronic Design Content (Prof. Sarala P)", "Room: BCA-102", day="Monday"),
        make_item("1:00 PM - 3:00 PM", "Machine Learning Lab (Prof. Harshitha)", "Lab Block", day="Monday"),
        # Tuesday
        make_item("9:00 AM - 10:00 AM", "Python Programming (Prof. Mohan Kumar N.S)", "Room: BCA-102", day="Tuesday"),
        make_item("10:00 AM - 11:00 AM", "Database Management Systems (Prof. Sarala P)", "Room: BCA-103", day="Tuesday"),
        make_item("11:15 AM - 12:15 PM", "Business Communication (Prof. Gayathri)", "EWSBM Block", day="Tuesday"),
        make_item("1:00 PM - 2:30 PM", "Software Testing Lab (Prof. Shweta Vijayanand)", "Lab Block", day="Tuesday"),
        # Wednesday
        make_item("9:00 AM - 10:00 AM", "Electronic Design Content (Prof. Sarala P)", "Room: BCA-102", day="Wednesday"),
        make_item("10:00 AM - 11:00 AM", "Mobile Application Development (Prof. Mohan Kumar N.S)", "Room: BCA-102", day="Wednesday"),
        make_item("11:15 AM - 12:15 PM", "Financial Accounting (Prof. Syeda Ashraf Unnisa)", "Commerce Block", day="Wednesday"),
        make_item("1:00 PM - 3:00 PM", "Android & Python Project Lab (Prof. Harshitha)", "Lab Block", day="Wednesday"),
        # Thursday
        make_item("9:00 AM - 10:00 AM", "Software Testing (Prof. Shweta Vijayanand)", "Room: BCA-102", day="Thursday"),
        make_item("10:00 AM - 11:00 AM", "Machine Learning Theory (Prof. Harshitha)", "Room: BCA-104", day="Thursday"),
        make_item("11:15 AM - 12:15 PM", "Principles of Management (Prof. Leela)", "EWSBM Block", day="Thursday"),
        make_item("1:00 PM - 2:30 PM", "Aptitude & Placement Training (Prof. Shri Lakshmi)", "Seminar Hall", day="Thursday"),
        # Friday
        make_item("9:00 AM - 10:00 AM", "Python Programming (Prof. Mohan Kumar N.S)", "Room: BCA-102", day="Friday"),
        make_item("10:00 AM - 11:00 AM", "Corporate Accounting (Prof. Sudeep Naik)", "Commerce Block", day="Friday"),
        make_item("11:15 AM - 12:15 PM", "Digital Marketing (Prof. Shilpa)", "EWSBM Block", day="Friday"),
        make_item("1:00 PM - 3:00 PM", "Mobile App Dev Lab (Prof. Shweta Vijayanand)", "Lab Block", day="Friday"),
        # Saturday
        make_item("9:00 AM - 10:30 AM", "Hackathon & Coding Club (Prof. Mohan Kumar N.S)", "Auditorium", day="Saturday"),
        make_item("10:45 AM - 12:00 PM", "Project Viva & Mentoring (All Dept Faculty)", "Department Rooms", day="Saturday"),
        make_item("12:00 PM - 1:00 PM", "Sports & Cultural Activities", "Play Ground", day="Saturday"),
    ],
    "faculty": [
        make_item("Prof. Mohan Kumar N.S - HOD", "Dept: Computer Science", "M.Tech"),
        make_item("Prof. Shweta Vijayanand", "Dept: Computer Science", "MCA"),
        make_item("Prof. Sarala P", "Dept: Computer Science", "MCA"),
        make_item("Prof. Harshitha", "Dept: Computer Science", "MCA"),
        make_item("Prof. Shri Lakshmi", "Dept: Computer Science", "B.Ed"),
        make_item("Prof. Gayathri - HOD", "Dept: Business Management", "MBA"),
        make_item("Prof. Leela", "Dept: Business Management", "MBA"),
        make_item("Prof. Shilpa", "Dept: Business Management", "MBA"),
        make_item("Prof. Syeda Ashraf Unnisa - HOD", "Dept: Commerce", "M.Com"),
        make_item("Prof. Sudeep Naik", "Dept: Commerce", "M.Com"),
        make_item("Prof. Pallavi Manasali", "Dept: Commerce", "M.Com"),
    ],
    "announcements": [
        make_item("Monday Assembly & Attendance Review", "Morning department briefing at 9:00 AM in Seminar Hall", "Monday • Academic", day="Monday", category="Academic"),
        make_item("Mobile App Lab Record Submission", "Submit Lab Record #4 before 3:00 PM in Lab Block", "Monday • Academic", day="Monday", category="Academic"),
        make_item("Hackathon Registration Open", "Inter-department coding challenge briefing at 11:30 AM", "Tuesday • Events", day="Tuesday", category="Events"),
        make_item("Placement & Resume Workshop", "Pre-placement training at 1:30 PM (Bring resume & ID card)", "Wednesday • Placements", day="Wednesday", category="Placements"),
        make_item("Internal Assessment Exam Notice", "Unit test timetable published on department notice board", "Thursday • Exams", day="Thursday", category="Exams"),
        make_item("Department Project Viva Review", "Present project prototypes & PPTs in Lab Block", "Friday • Academic", day="Friday", category="Academic"),
        make_item("Sports & Cultural Practice", "Open ground practice from 12:00 PM onwards", "Saturday • Events", day="Saturday", category="Events"),
        make_item("Library Extended Study Hours", "Main Reference Library open until 5:30 PM on weekdays", "All Week • Academic", day="All", category="Academic"),
        make_item("College Photo Session & ID Check", "Students wear formal uniform and blazer for department photos", "All Week • General", day="All", category="Events"),
    ],
    "canteen": [
        make_item("Breakfast Special", "Idli, Vada, Dosa, Upma, Poori, Pongal & Tea/Coffee", "Available: 8:00 AM - 10:30 AM"),
        make_item("Lunch Menu", "Veg Meals, Rice Bath, Chapati, Paneer Curry, Noodles", "Available: 12:30 PM - 2:30 PM"),
        make_item("Snacks & Beverages", "Samosa, Puffs, Cool Drinks, Tea & Coffee", "Available all day"),
    ],
    "bus": [
        make_item("EWSBM Stop", "ETA: 5 min", "Morning: 8:15 AM - Afternoon: 4:30 PM"),
        make_item("Nursing Stop", "ETA: 7 min", "Morning: 8:15 AM - Afternoon: 3:30 PM"),
    ],
    "departments": [
        make_item("Engineering Block", "Computer Science, Electronics", "Open: 9:00 AM - 4:00 PM"),
        make_item("Nursing Department", "Nursing department building", "Open: 9:00 AM - 4:00 PM"),
        make_item("Business Management", "East-West School of Business Management", "Open: 9:00 AM - 4:00 PM"),
        make_item("PUC & Diploma", "PUC and Diploma department", "Open: 9:00 AM - 4:00 PM"),
    ],
    "library": [
        make_item("Main Reference Library", "E-books, physical journals, and study space", "Open: 9:00 AM - 5:00 PM"),
        make_item("Digital Resource Center", "Computer terminals with high-speed internet", "Open: 9:00 AM - 5:00 PM"),
    ],
    "events": [
        make_item("Hackathon Event", "Saturday 9:00 AM - Auditorium", "Coding competition across streams"),
        make_item("Sports Day", "College athletic and field competitions", "Venue: Playground"),
        make_item("Cultural Fest", "Annual college cultural event", "Venue: Open Stage"),
    ],
    "admissions": [
        make_item("Available Courses", "BCA, BBA, BBA-Aviation, B.Com", "Academic learning and career focus"),
        make_item("Admission Office", "Near Main Block - Ground Floor", "Timing: 9:00 AM - 4:00 PM"),
        make_item("Contact Details", "Phone: 098806 22638", "Email: ewsbmynk2020@gmail.com"),
    ],
    "contact": [
        make_item("Campus Address", "13th A Main Road, Sector A, Yelahanka New Town, Bengaluru", "Karnataka - 560064"),
        make_item("Phone Desk", "098806 22638", "Tap card to open phone dialer"),
        make_item("Email / Web", "Email: ewsbmynk2020@gmail.com", "Website: ewsbm.edu.in"),
    ],
    "sos": [
        make_item("Campus Security Gate", "Main Gate Security Desk (24/7)", "Tap button above to navigate to Main Gate"),
        make_item("College Office Helpdesk", "Phone: 098806 22638", "Tap card to call college office"),
        make_item("Police Helpline", "Phone: 112", "24x7 National Emergency Police"),
        make_item("Ambulance Helpline", "Phone: 108", "24x7 Medical Emergency Service"),
        make_item("Women & Anti-Ragging Cell", "Women: 1091  |  Anti-Ragging: 1800-180-5522", "Tap card to call Women Helpline (1091)"),
    ],
    "languages": [
        make_item("English", "Default campus navigation language", "Code: en"),
        make_item("ಕನ್ನಡ (Kannada)", "Kannada headings & quick navigation labels", "Code: kn"),
        make_item("हिन्दी (Hindi)", "Hindi headings & quick navigation labels", "Code: hi"),
    ],
    "about": [
        make_item("EWSBM Navigator", "Python-powered Android Campus Navigation App", "East-West School of Business Management"),
        make_item("Key Features", "Dijkstra shortest-path routing, live GPS, day-wise timetable", "11 campus waypoints & 13 service modules"),
        make_item("Campus Location", "Yelahanka New Town, Bengaluru - 560064", "Website: ewsbm.edu.in"),
    ],
}


def _get_prefs(context):
    """Open Android SharedPreferences in private mode."""
    return context.getSharedPreferences(PREF_NAME, 0)


class AppDataManager:
    """Handles storing and reading app state in Android SharedPreferences."""

    @staticmethod
    def is_admin(context):
        return bool(_get_prefs(context).getBoolean(ADMIN_KEY, False))

    @staticmethod
    def set_admin(context, is_admin):
        _get_prefs(context).edit().putBoolean(ADMIN_KEY, bool(is_admin)).apply()

    @staticmethod
    def verify_admin_pin(pin):
        if pin is None:
            return False
        return pin.strip() == DEFAULT_PIN

    @staticmethod
    def get_language(context):
        lang = _get_prefs(context).getString(LANG_KEY, "en")
        if lang in ("en", "kn", "hi"):
            return lang
        return "en"

    @staticmethod
    def set_language(context, lang_code):
        if lang_code not in ("en", "kn", "hi"):
            lang_code = "en"
        _get_prefs(context).edit().putString(LANG_KEY, lang_code).apply()
        return lang_code

    @staticmethod
    def _get_id_list(context, key):
        raw = _get_prefs(context).getString(key, None)
        if not raw:
            return []
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                return [str(x) for x in data]
        except Exception:
            pass
        return []

    @classmethod
    def get_favorites(cls, context):
        return cls._get_id_list(context, FAVORITES_KEY)

    @classmethod
    def is_favorite(cls, context, location_id):
        return location_id in cls.get_favorites(context)

    @classmethod
    def toggle_favorite(cls, context, location_id):
        favs = cls.get_favorites(context)
        if location_id in favs:
            favs.remove(location_id)
            saved = False
        else:
            favs.insert(0, location_id)
            saved = True
        _get_prefs(context).edit().putString(FAVORITES_KEY, json.dumps(favs)).apply()
        return saved

    @classmethod
    def get_recent_destinations(cls, context):
        return cls._get_id_list(context, RECENTS_KEY)

    @classmethod
    def record_recent_destination(cls, context, location_id):
        if not location_id:
            return
        recents = cls.get_recent_destinations(context)
        if location_id in recents:
            recents.remove(location_id)
        recents.insert(0, location_id)
        recents = recents[:4]
        _get_prefs(context).edit().putString(RECENTS_KEY, json.dumps(recents)).apply()

    @staticmethod
    def save_live_position(context, x_percent, y_percent, nearest_id, nearest_name):
        payload = {
            "x": float(x_percent),
            "y": float(y_percent),
            "id": str(nearest_id),
            "name": str(nearest_name),
        }
        _get_prefs(context).edit().putString(LIVE_POS_KEY, json.dumps(payload)).apply()

    @staticmethod
    def get_live_position(context):
        raw = _get_prefs(context).getString(LIVE_POS_KEY, None)
        if raw:
            try:
                data = json.loads(raw)
                return (
                    float(data.get("x", 45.0)),
                    float(data.get("y", 90.0)),
                    str(data.get("id", "main_gate")),
                    str(data.get("name", "Main Gate")),
                )
            except Exception:
                pass
        return (45.0, 90.0, "main_gate", "Main Gate")

    @staticmethod
    def get_default_section_data(section_key):
        if section_key in DEFAULT_SECTIONS:
            return [dict(item) for item in DEFAULT_SECTIONS[section_key]]
        return [make_item(f"{section_key} Item 1", f"Sample details for {section_key}", "Info line")]

    @staticmethod
    def _needs_upgrade(section_key, parsed_items):
        """Upgrade legacy placeholder or pre-weekday timetable/announcements data."""
        if not parsed_items:
            return False
        first = parsed_items[0]
        if not isinstance(first, dict):
            return True
        if len(parsed_items) == 1 and first.get("title") == f"{section_key} Item 1" and section_key in DEFAULT_SECTIONS:
            return True
        if section_key in ("timetable", "announcements") and not first.get("day"):
            return True
        return False

    @classmethod
    def get_section_data(cls, context, section_key):
        raw = _get_prefs(context).getString(section_key, None)
        if not raw:
            defaults = cls.get_default_section_data(section_key)
            cls.save_section_data(context, section_key, defaults)
            return defaults
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                if cls._needs_upgrade(section_key, parsed):
                    defaults = cls.get_default_section_data(section_key)
                    cls.save_section_data(context, section_key, defaults)
                    return defaults

                cleaned = []
                for entry in parsed:
                    if isinstance(entry, dict):
                        cleaned.append(
                            make_item(
                                str(entry.get("title", "")),
                                str(entry.get("line1", "")),
                                str(entry.get("line2", "")),
                                day=str(entry.get("day", "")),
                                category=str(entry.get("category", "")),
                            )
                        )
                return cleaned
        except Exception:
            pass
        return cls.get_default_section_data(section_key)

    @classmethod
    def get_items_for_day(cls, context, section_key, day_name):
        """Return (original_index, item) pairs matching the selected weekday or 'All'."""
        items = cls.get_section_data(context, section_key)
        target = SHORT_DAY_MAP.get(day_name, day_name)
        matches = []
        for idx, item in enumerate(items):
            item_day = item.get("day", "")
            if target == "All" or item_day == target or (section_key == "announcements" and item_day == "All"):
                matches.append((idx, item))
        return matches

    @staticmethod
    def save_section_data(context, section_key, data):
        _get_prefs(context).edit().putString(section_key, json.dumps(data)).apply()

    @classmethod
    def add_item(cls, context, section_key, new_item):
        items = cls.get_section_data(context, section_key)
        items.append(
            make_item(
                str(new_item.get("title", "")).strip(),
                str(new_item.get("line1", "")).strip(),
                str(new_item.get("line2", "")).strip(),
                day=str(new_item.get("day", "")).strip(),
                category=str(new_item.get("category", "")).strip(),
            )
        )
        cls.save_section_data(context, section_key, items)

    @classmethod
    def update_item(cls, context, section_key, index, updated_item):
        items = cls.get_section_data(context, section_key)
        if 0 <= index < len(items):
            existing = items[index]
            items[index] = make_item(
                str(updated_item.get("title", "")).strip(),
                str(updated_item.get("line1", "")).strip(),
                str(updated_item.get("line2", "")).strip(),
                day=str(updated_item.get("day", existing.get("day", ""))).strip(),
                category=str(updated_item.get("category", existing.get("category", ""))).strip(),
            )
            cls.save_section_data(context, section_key, items)

    @classmethod
    def delete_item(cls, context, section_key, index):
        items = cls.get_section_data(context, section_key)
        if 0 <= index < len(items):
            del items[index]
            cls.save_section_data(context, section_key, items)

    @classmethod
    def reset_section(cls, context, section_key):
        cls.save_section_data(context, section_key, cls.get_default_section_data(section_key))
