"""MainActivity implemented in Python with scroll-position preservation."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jclass, jvoid, static_proxy

from app_data_manager import AppDataManager
from campus_repository import CampusRepository
from ui_helper import ClickProxy, RunnableProxy, TextWatcherProxy, UiHelper

Button = jclass("android.widget.Button")
Color = jclass("android.graphics.Color")
EditText = jclass("android.widget.EditText")
Gravity = jclass("android.view.Gravity")
ImageView = jclass("android.widget.ImageView")
Intent = jclass("android.content.Intent")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
RDrawable = jclass("com.example.collegenavigation.R$drawable")
ScrollView = jclass("android.widget.ScrollView")
TextView = jclass("android.widget.TextView")
Typeface = jclass("android.graphics.Typeface")

SERVICE_TILES = [
    ("🗺", "Campus Map", "map", UiHelper.BLUE),
    ("📅", "Timetable", "timetable", UiHelper.PURPLE),
    ("👨‍🏫", "Faculty Details", "faculty", UiHelper.GREEN),
    ("📢", "Announcements", "announcements", UiHelper.ORANGE),
    ("🍽", "Canteen Menu", "canteen", UiHelper.RED),
    ("🚌", "Bus Tracking", "bus", UiHelper.TEAL),
    ("🏢", "Departments", "departments", UiHelper.INDIGO),
    ("📚", "Library", "library", UiHelper.PINK),
    ("🆘", "Emergency SOS", "sos", UiHelper.RED),
    ("🎉", "Events", "events", UiHelper.ORANGE),
    ("🎓", "Admissions", "admissions", UiHelper.BLUE),
    ("🌐", "Languages", "languages", UiHelper.BLUE_DARK),
    ("☎", "Contact", "contact", UiHelper.TEAL),
    ("ℹ", "About App", "about", UiHelper.INDIGO),
]


class MainActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Home dashboard activity that preserves scroll position when returning from modules."""

    @constructor([])
    def __init__(self):
        super().__init__()
        self.scroll_view = None
        self.saved_scroll_y = 0
        self.admin_bar = None
        self.admin_status = None
        self.admin_btn = None
        self.search_box = None
        self.saved_places_container = None
        self.section_heading = None
        self.quick_heading = None
        self.bottom_nav_holder = None

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)
        self._build_ui()

    @Override(jvoid, [])
    def onPause(self):  # noqa: N802
        Activity.onPause(self)
        if self.scroll_view is not None:
            self.saved_scroll_y = int(self.scroll_view.getScrollY())

    @Override(jvoid, [])
    def onRestart(self):  # noqa: N802
        Activity.onRestart(self)
        # Refresh dynamic state in-place without resetting the user's ScrollView position
        self._refresh_dynamic_parts()
        if self.scroll_view is not None:
            target_y = self.saved_scroll_y
            self.scroll_view.post(RunnableProxy(lambda: self.scroll_view.scrollTo(0, target_y)))

    def _open_route_to(self, dest_name):
        from route_screen import RouteActivity
        intent = Intent(self, RouteActivity)
        intent.putExtra("destination_name", dest_name)
        self.startActivity(intent)

    def _open_feature(self, ftype, ftitle):
        if ftype == "map":
            from map_screen import MapActivity
            self.startActivity(Intent(self, MapActivity))
            return
        from feature_screen import FeatureActivity
        intent = Intent(self, FeatureActivity)
        intent.putExtra("feature_type", ftype)
        intent.putExtra("feature_title", ftitle)
        self.startActivity(intent)

    def _refresh_dynamic_parts(self):
        """Update Admin bar, language labels, and saved places without rebuilding ScrollView."""
        is_admin = AppDataManager.is_admin(self)
        lang = AppDataManager.get_language(self)

        if self.admin_bar is not None:
            self.admin_bar.setBackgroundColor(Color.rgb(232, 245, 233) if is_admin else Color.WHITE)
            self.admin_status.setText("🔑 Admin Access Active" if is_admin else "👤 Student Mode")
            self.admin_status.setTextColor(Color.rgb(27, 94, 32) if is_admin else UiHelper.BLUE_DARK)
            self.admin_btn.setText("Logout Admin" if is_admin else "🔑 Admin Login")

        if self.search_box is not None:
            search_hint = {
                "en": "🔎  Search locations, faculty, or services...",
                "kn": "🔎  ಸ್ಥಳಗಳು, ಬೋಧಕರು ಅಥವಾ ಸೇವೆಗಳನ್ನು ಹುಡುಕಿ...",
                "hi": "🔎  स्थान, संकाय या सेवाएं खोजें...",
            }.get(lang, "🔎  Search locations, faculty, or services...")
            self.search_box.setHint(search_hint)

        if self.section_heading is not None:
            self.section_heading.setText({
                "en": "Campus Services",
                "kn": "ಕ್ಯಾಂಪಸ್ ಸೇವೆಗಳು (Campus Services)",
                "hi": "कैंपस सेवाएं (Campus Services)",
            }.get(lang, "Campus Services"))

        if self.quick_heading is not None:
            self.quick_heading.setText({
                "en": "Quick Navigation",
                "kn": "ತ್ವರಿತ ಮಾರ್ಗದರ್ಶನ (Quick Navigation)",
                "hi": "त्वरित नेविगेशन (Quick Navigation)",
            }.get(lang, "Quick Navigation"))

        if self.saved_places_container is not None:
            self.saved_places_container.removeAllViews()
            fav_ids = AppDataManager.get_favorites(self)
            recent_ids = AppDataManager.get_recent_destinations(self)
            if fav_ids or recent_ids:
                saved_heading = TextView(self)
                saved_heading.setText("Saved & Recent Places")
                saved_heading.setTextColor(UiHelper.BLUE_DARK)
                saved_heading.setTextSize(18.0)
                saved_heading.setTypeface(None, Typeface.BOLD)
                saved_heading.setPadding(22, 14, 22, 4)
                self.saved_places_container.addView(saved_heading)

                seen_ids = set()
                for loc_id in fav_ids:
                    loc = CampusRepository.get_by_id(loc_id)
                    seen_ids.add(loc.id)
                    card = UiHelper.coming_card(self, loc.name, "Favorite • Tap to navigate   ›", "⭐")
                    card.setOnClickListener(ClickProxy(lambda _v, name=loc.name: self._open_route_to(name)))
                    self.saved_places_container.addView(card, UiHelper.margin_params())

                for loc_id in recent_ids:
                    if loc_id in seen_ids:
                        continue
                    loc = CampusRepository.get_by_id(loc_id)
                    seen_ids.add(loc.id)
                    card = UiHelper.coming_card(self, loc.name, "Recent destination • Tap to navigate   ›", "🕘")
                    card.setOnClickListener(ClickProxy(lambda _v, name=loc.name: self._open_route_to(name)))
                    self.saved_places_container.addView(card, UiHelper.margin_params())

        if self.bottom_nav_holder is not None:
            self.bottom_nav_holder.removeAllViews()
            self.bottom_nav_holder.addView(UiHelper.bottom_nav(self, "home"), LayoutParams(-1, -2))

    def _build_ui(self):
        screen = LinearLayout(self)
        screen.setOrientation(LinearLayout.VERTICAL)
        screen.setBackgroundColor(UiHelper.LIGHT_BG)
        screen.setFocusableInTouchMode(True)
        screen.requestFocus()

        # Top Admin Bar
        self.admin_bar = LinearLayout(self)
        self.admin_bar.setOrientation(LinearLayout.HORIZONTAL)
        self.admin_bar.setGravity(Gravity.CENTER_VERTICAL)
        self.admin_bar.setPadding(22, 10, 22, 10)

        self.admin_status = TextView(self)
        self.admin_status.setTextSize(14.0)
        self.admin_status.setTypeface(None, Typeface.BOLD)
        self.admin_bar.addView(self.admin_status, LayoutParams(0, -2, 1.0))

        self.admin_btn = Button(self)
        self.admin_btn.setTextSize(13.0)
        self.admin_btn.setAllCaps(False)
        self.admin_btn.setOnClickListener(
            ClickProxy(lambda _v: UiHelper.show_admin_login_dialog(self, self._refresh_dynamic_parts))
        )
        self.admin_bar.addView(self.admin_btn, LayoutParams(-2, -2))
        screen.addView(self.admin_bar)

        self.scroll_view = ScrollView(self)
        root = LinearLayout(self)
        root.setOrientation(LinearLayout.VERTICAL)
        root.setPadding(0, 0, 0, 16)
        self.scroll_view.addView(root)

        # Hero Banner
        hero = LinearLayout(self)
        hero.setOrientation(LinearLayout.VERTICAL)
        hero.setGravity(Gravity.CENTER)
        hero.setPadding(26, 30, 26, 30)
        hero.setBackground(UiHelper.gradient(UiHelper.BLUE_DARK, UiHelper.SKY, 0))
        hero.setElevation(10.0)

        icon = ImageView(self)
        icon.setImageResource(RDrawable.app_icon)
        hero.addView(icon, LayoutParams(96, 96))

        college = TextView(self)
        college.setText("East-West School of Business")
        college.setTextColor(Color.WHITE)
        college.setTextSize(22.0)
        college.setTypeface(None, Typeface.BOLD)
        college.setGravity(Gravity.CENTER)
        college.setPadding(0, 12, 0, 0)
        hero.addView(college)

        sub = TextView(self)
        sub.setText("College Navigation App")
        sub.setTextColor(Color.rgb(222, 239, 255))
        sub.setTextSize(16.0)
        sub.setGravity(Gravity.CENTER)
        sub.setPadding(0, 5, 0, 0)
        hero.addView(sub)
        root.addView(hero)

        # Unified Smart Search
        self.search_box = EditText(self)
        self.search_box.setTextSize(15.0)
        self.search_box.setTextColor(UiHelper.TEXT)
        self.search_box.setPadding(22, 18, 22, 18)
        self.search_box.setBackground(UiHelper.card(Color.WHITE, 22))
        self.search_box.setElevation(8.0)
        self.search_box.setSingleLine(True)
        root.addView(self.search_box, UiHelper.margin_params())

        search_results = LinearLayout(self)
        search_results.setOrientation(LinearLayout.VERTICAL)
        root.addView(search_results, LayoutParams(-1, -2))

        def on_search_change(query_text):
            search_results.removeAllViews()
            q = query_text.strip().lower()
            if not q:
                return

            shown = 0
            for loc in CampusRepository.get_locations(include_trees=False):
                if q in loc.name.lower() or q in loc.type.lower() or q in loc.description.lower():
                    card = UiHelper.coming_card(self, loc.name, f"{loc.type} • Tap for directions   ›", "📍")
                    card.setOnClickListener(ClickProxy(lambda _v, name=loc.name: self._open_route_to(name)))
                    search_results.addView(card, UiHelper.margin_params())
                    shown += 1
                    if shown >= 6:
                        return

            for icon_str, title_str, ftype, _col in SERVICE_TILES:
                if q in title_str.lower():
                    card = UiHelper.coming_card(self, title_str, "Campus Service • Tap to open   ›", icon_str)
                    card.setOnClickListener(ClickProxy(lambda _v, t=ftype, ttl=title_str: self._open_feature(t, ttl)))
                    search_results.addView(card, UiHelper.margin_params())
                    shown += 1
                    if shown >= 6:
                        return

            for icon_str, title_str, ftype, _col in SERVICE_TILES:
                if ftype == "map":
                    continue
                for item in AppDataManager.get_section_data(self, ftype):
                    combined = f"{item.get('title', '')} {item.get('line1', '')} {item.get('line2', '')}".lower()
                    if q in combined:
                        detail = f"{title_str}: {item.get('line1', '')}   ›"
                        card = UiHelper.coming_card(self, item.get("title", ""), detail, icon_str)
                        card.setOnClickListener(ClickProxy(lambda _v, t=ftype, ttl=title_str: self._open_feature(t, ttl)))
                        search_results.addView(card, UiHelper.margin_params())
                        shown += 1
                        if shown >= 6:
                            return

            if shown == 0:
                from route_screen import RouteActivity
                open_btn = UiHelper.primary_button(self, "Open Route Planner")
                open_btn.setOnClickListener(ClickProxy(lambda _v: self.startActivity(Intent(self, RouteActivity))))
                search_results.addView(open_btn, UiHelper.margin_params())

        self.search_box.addTextChangedListener(TextWatcherProxy(on_search_change))

        # Saved & Recent Container (updated in-place without losing scroll position)
        self.saved_places_container = LinearLayout(self)
        self.saved_places_container.setOrientation(LinearLayout.VERTICAL)
        root.addView(self.saved_places_container, LayoutParams(-1, -2))

        # Campus Services Grid
        self.section_heading = TextView(self)
        self.section_heading.setTextColor(UiHelper.BLUE_DARK)
        self.section_heading.setTextSize(19.0)
        self.section_heading.setTypeface(None, Typeface.BOLD)
        self.section_heading.setPadding(22, 14, 22, 4)
        root.addView(self.section_heading)

        def make_tile(icon_str, title_str, ftype, color):
            box = LinearLayout(self)
            box.setOrientation(LinearLayout.VERTICAL)
            box.setGravity(Gravity.CENTER)
            icon_tile = UiHelper.feature_tile(self, icon_str, title_str, color)
            label = UiHelper.feature_label(self, title_str)
            box.addView(icon_tile, LayoutParams(-1, UiHelper.dp(self, 165)))
            box.addView(label, LayoutParams(-1, -2))

            handler = ClickProxy(lambda _v, t=ftype, ttl=title_str: self._open_feature(t, ttl))
            box.setOnClickListener(handler)
            icon_tile.setOnClickListener(handler)
            label.setOnClickListener(handler)
            return box

        for i in range(0, len(SERVICE_TILES), 2):
            row = LinearLayout(self)
            row.setOrientation(LinearLayout.HORIZONTAL)
            row.addView(make_tile(*SERVICE_TILES[i]), UiHelper.icon_half_params(self, 18, 8))
            if i + 1 < len(SERVICE_TILES):
                row.addView(make_tile(*SERVICE_TILES[i + 1]), UiHelper.icon_half_params(self, 8, 18))
            root.addView(row)

        # Quick Navigation
        self.quick_heading = TextView(self)
        self.quick_heading.setTextColor(UiHelper.BLUE_DARK)
        self.quick_heading.setTextSize(18.0)
        self.quick_heading.setTypeface(None, Typeface.BOLD)
        self.quick_heading.setPadding(22, 18, 22, 4)
        root.addView(self.quick_heading)

        quick_items = [
            ("🏫", "Engineering Block", "Start navigation to Engineering Block", "Engineering Block"),
            ("🍽", "Canteen", "Start navigation to canteen", "Canteen"),
            ("🎓", "PUC & Diploma", "Start navigation to PUC and Diploma block", "PUC & Diploma Department"),
        ]
        for emoji, title_str, body, dest_name in quick_items:
            card = UiHelper.coming_card(self, title_str, f"{body}   ›", emoji)
            card.setOnClickListener(ClickProxy(lambda _v, d=dest_name: self._open_route_to(d)))
            root.addView(card, UiHelper.margin_params())

        screen.addView(self.scroll_view, LayoutParams(-1, 0, 1.0))

        self.bottom_nav_holder = LinearLayout(self)
        self.bottom_nav_holder.setOrientation(LinearLayout.VERTICAL)
        screen.addView(self.bottom_nav_holder, LayoutParams(-1, -2))

        self._refresh_dynamic_parts()
        self.setContentView(screen)
