"""FeatureActivity implemented in Python with day-wise Timetable, Announcements, and Admin CRUD."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jarray, jclass, jvoid, static_proxy

from app_data_manager import AppDataManager, SHORT_DAY_MAP, WEEKDAYS, get_today_name
from ui_helper import ClickProxy, DialogClickProxy, TextWatcherProxy, UiHelper

AlertDialogBuilder = jclass("android.app.AlertDialog$Builder")
AndroidRLayout = jclass("android.R$layout")
ArrayAdapter = jclass("android.widget.ArrayAdapter")
Button = jclass("android.widget.Button")
Color = jclass("android.graphics.Color")
EditText = jclass("android.widget.EditText")
Gravity = jclass("android.view.Gravity")
HorizontalScrollView = jclass("android.widget.HorizontalScrollView")
Intent = jclass("android.content.Intent")
JString = jclass("java.lang.String")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
ScrollView = jclass("android.widget.ScrollView")
Spinner = jclass("android.widget.Spinner")
TextView = jclass("android.widget.TextView")
Toast = jclass("android.widget.Toast")
Typeface = jclass("android.graphics.Typeface")


class FeatureActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Campus service detail, day-wise Timetable/Announcements, and Admin CMS activity."""

    HERO_META = {
        "timetable": ("📅", UiHelper.BLUE_DARK, UiHelper.SKY),
        "faculty": ("👨‍🏫", UiHelper.PURPLE, UiHelper.SKY),
        "announcements": ("📢", UiHelper.BLUE_DARK, UiHelper.ORANGE),
        "canteen": ("🍽", UiHelper.ORANGE, UiHelper.RED),
        "bus": ("🚌", UiHelper.BLUE, UiHelper.GREEN),
        "departments": ("🏢", UiHelper.BLUE_DARK, UiHelper.PURPLE),
        "library": ("📚", UiHelper.GREEN, UiHelper.SKY),
        "events": ("🎉", UiHelper.PURPLE, UiHelper.ORANGE),
        "admissions": ("🎓", UiHelper.BLUE_DARK, UiHelper.PURPLE),
        "contact": ("☎", UiHelper.BLUE_DARK, UiHelper.TEAL),
        "sos": ("🆘", UiHelper.RED, Color.rgb(160, 20, 20)),
        "languages": ("🌐", UiHelper.BLUE_DARK, UiHelper.INDIGO),
        "about": ("ℹ", UiHelper.INDIGO, UiHelper.SKY),
    }

    @constructor([])
    def __init__(self):
        super().__init__()
        self.cards_container = None
        self.day_banner = None
        self.feature_type = "announcements"
        self.feature_title = "Announcements"
        self.is_admin = False
        self.filter_text = ""
        self.today_name = get_today_name()
        self.selected_day = "Monday"
        self.day_buttons = {}

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)

        intent = self.getIntent()
        ft = intent.getStringExtra("feature_type")
        ttl = intent.getStringExtra("feature_title")
        self.feature_type = str(ft) if ft is not None else "announcements"
        self.feature_title = str(ttl) if ttl is not None else "Feature"
        self.is_admin = AppDataManager.is_admin(self)
        self.today_name = get_today_name()

        if self.feature_type == "timetable":
            self.selected_day = self.today_name if self.today_name in WEEKDAYS else "Monday"
        elif self.feature_type == "announcements":
            self.selected_day = "All"

        screen = LinearLayout(self)
        screen.setOrientation(LinearLayout.VERTICAL)
        screen.setBackgroundColor(UiHelper.LIGHT_BG)
        screen.setFocusableInTouchMode(True)
        screen.requestFocus()
        screen.addView(UiHelper.toolbar(self, self.feature_title, True))

        # Top Admin Bar
        bar = LinearLayout(self)
        bar.setOrientation(LinearLayout.HORIZONTAL)
        bar.setGravity(Gravity.CENTER_VERTICAL)
        bar.setPadding(22, 12, 22, 12)
        bar.setBackgroundColor(Color.rgb(232, 245, 233) if self.is_admin else Color.WHITE)

        label = TextView(self)
        label.setText("🔑 Admin Access Active" if self.is_admin else "👤 Student View (Read Only)")
        label.setTextSize(14.0)
        label.setTypeface(None, Typeface.BOLD)
        label.setTextColor(Color.rgb(27, 94, 32) if self.is_admin else UiHelper.BLUE_DARK)
        bar.addView(label, LayoutParams(0, -2, 1.0))

        toggle = Button(self)
        toggle.setText("Logout Admin" if self.is_admin else "🔑 Admin Login")
        toggle.setTextSize(13.0)
        toggle.setAllCaps(False)
        toggle.setOnClickListener(ClickProxy(lambda _v: UiHelper.show_admin_login_dialog(self, lambda: self.recreate())))
        bar.addView(toggle, LayoutParams(-2, -2))
        screen.addView(bar)

        scroll = ScrollView(self)
        root = LinearLayout(self)
        root.setOrientation(LinearLayout.VERTICAL)
        root.setPadding(0, 8, 0, 18)
        scroll.addView(root)

        self._add_hero(root)

        if self.feature_type in ("timetable", "announcements"):
            self._add_day_selector(root)

        if self.feature_type == "sos":
            sos_nav = UiHelper.primary_button(self, "🧭 Navigate to Main Gate Security")
            sos_nav.setBackground(UiHelper.gradient(Color.rgb(180, 30, 30), UiHelper.RED, 20))
            sos_nav.setOnClickListener(ClickProxy(self._navigate_to_gate))
            root.addView(sos_nav, UiHelper.margin_params())

        if self.is_admin:
            admin_row = LinearLayout(self)
            admin_row.setOrientation(LinearLayout.HORIZONTAL)

            add_btn = UiHelper.primary_button(self, "➕ Add Entry")
            add_btn.setBackground(UiHelper.gradient(Color.rgb(16, 124, 65), Color.rgb(38, 166, 91), 20))
            add_btn.setOnClickListener(ClickProxy(lambda _v: self._show_add_dialog()))

            reset_btn = UiHelper.primary_button(self, "↺ Reset")
            reset_btn.setBackground(UiHelper.gradient(UiHelper.BLUE_DARK, UiHelper.BLUE, 20))
            reset_btn.setOnClickListener(ClickProxy(self._confirm_reset))

            add_lp = LayoutParams(0, -2, 1.0)
            add_lp.setMargins(0, 0, 10, 0)
            reset_lp = LayoutParams(-2, -2)
            admin_row.addView(add_btn, add_lp)
            admin_row.addView(reset_btn, reset_lp)
            root.addView(admin_row, UiHelper.margin_params())

        filter_input = EditText(self)
        filter_input.setHint(f"🔎 Filter {self.feature_title} entries...")
        filter_input.setTextSize(14.0)
        filter_input.setPadding(20, 14, 20, 14)
        filter_input.setBackground(UiHelper.card(Color.WHITE, 18))
        filter_input.setSingleLine(True)
        filter_input.addTextChangedListener(TextWatcherProxy(self._on_filter_change))
        root.addView(filter_input, UiHelper.margin_params())

        self.cards_container = LinearLayout(self)
        self.cards_container.setOrientation(LinearLayout.VERTICAL)
        root.addView(self.cards_container)

        self._render_cards()

        screen.addView(scroll, LayoutParams(-1, 0, 1.0))
        bottom_tab = "help" if self.feature_type == "sos" else ("contact" if self.feature_type == "contact" else "home")
        screen.addView(UiHelper.bottom_nav(self, bottom_tab))
        self.setContentView(screen)

    def _add_day_selector(self, root):
        """Render weekday filter chips and today's schedule status banner."""
        self.day_banner = TextView(self)
        self.day_banner.setTextSize(13.5)
        self.day_banner.setTypeface(None, Typeface.BOLD)
        self.day_banner.setTextColor(UiHelper.BLUE_DARK)
        self.day_banner.setPadding(20, 12, 20, 12)
        self.day_banner.setBackground(UiHelper.card(Color.rgb(240, 246, 255), 18))
        root.addView(self.day_banner, UiHelper.margin_params())

        chips_scroll = HorizontalScrollView(self)
        chips_scroll.setHorizontalScrollBarEnabled(False)
        chips_row = LinearLayout(self)
        chips_row.setOrientation(LinearLayout.HORIZONTAL)
        chips_row.setPadding(12, 4, 12, 4)
        chips_scroll.addView(chips_row)

        if self.feature_type == "timetable":
            tabs = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "All"]
        else:
            tabs = ["Today", "All", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

        self.day_buttons = {}
        for tab_label in tabs:
            btn = Button(self)
            btn.setText(tab_label)
            btn.setTextSize(12.5)
            btn.setAllCaps(False)
            btn.setOnClickListener(ClickProxy(lambda _v, t=tab_label: self._select_day_tab(t)))
            lp = LayoutParams(-2, -2)
            lp.setMargins(6, 2, 6, 2)
            chips_row.addView(btn, lp)
            self.day_buttons[tab_label] = btn

        root.addView(chips_scroll)
        self._refresh_day_tabs_ui()

    def _tab_to_day(self, tab_label):
        if tab_label == "Today":
            return self.today_name
        if tab_label == "All":
            return "All"
        return SHORT_DAY_MAP.get(tab_label, tab_label)

    def _select_day_tab(self, tab_label):
        self.selected_day = self._tab_to_day(tab_label)
        self._refresh_day_tabs_ui()
        self._render_cards()

    def _refresh_day_tabs_ui(self):
        if self.day_banner is None:
            return

        if self.feature_type == "timetable":
            if self.selected_day == "All":
                self.day_banner.setText(f"📅 Full Weekly Timetable (Today: {self.today_name})")
            elif self.today_name == "Sunday" and self.selected_day == "Monday":
                self.day_banner.setText("📅 Today is Sunday (Weekend) • Showing Monday Schedule")
            elif self.selected_day == self.today_name:
                self.day_banner.setText(f"📅 Today's Timetable ({self.selected_day})")
            else:
                self.day_banner.setText(f"📅 {self.selected_day} Timetable (Today: {self.today_name})")
        else:
            if self.selected_day == "All":
                self.day_banner.setText(f"📢 All Notices (Today is {self.today_name} — highlighted first)")
            else:
                self.day_banner.setText(f"📢 {self.selected_day} & General Campus Notices")

        for tab_label, btn in self.day_buttons.items():
            tab_day = self._tab_to_day(tab_label)
            if tab_label == "Today":
                is_active = self.selected_day == self.today_name
            else:
                is_active = self.selected_day == tab_day
            if is_active:
                btn.setBackground(UiHelper.gradient(UiHelper.BLUE, UiHelper.SKY, 30))
                btn.setTextColor(Color.WHITE)
            else:
                btn.setBackground(UiHelper.card(Color.WHITE, 30))
                btn.setTextColor(UiHelper.BLUE_DARK)
            btn.setPadding(24, 8, 24, 8)

    def _navigate_to_gate(self, _view):
        from route_screen import RouteActivity
        intent = Intent(self, RouteActivity)
        intent.putExtra("destination_id", "main_gate")
        self.startActivity(intent)

    def _on_filter_change(self, text):
        self.filter_text = text.strip().lower()
        self._render_cards()

    def _add_hero(self, root):
        emoji, c1, c2 = self.HERO_META.get(self.feature_type, ("📋", UiHelper.BLUE_DARK, UiHelper.SKY))
        box = LinearLayout(self)
        box.setOrientation(LinearLayout.VERTICAL)
        box.setGravity(Gravity.CENTER)
        box.setPadding(22, 26, 22, 26)
        box.setBackground(UiHelper.gradient(c1, c2, 24))
        box.setElevation(8.0)

        icon = TextView(self)
        icon.setText(emoji)
        icon.setTextSize(42.0)
        icon.setGravity(Gravity.CENTER)
        box.addView(icon)

        title_tv = TextView(self)
        title_tv.setText(self.feature_title)
        title_tv.setTextColor(Color.WHITE)
        title_tv.setTextSize(22.0)
        title_tv.setTypeface(None, Typeface.BOLD)
        title_tv.setGravity(Gravity.CENTER)
        box.addView(title_tv)

        sub_tv = TextView(self)
        if self.is_admin:
            sub_tv.setText("Admin Management Mode Active")
        elif self.feature_type in ("timetable", "announcements"):
            sub_tv.setText(f"Today: {self.today_name} • Real-World Schedule")
        else:
            sub_tv.setText(f"Official College {self.feature_title} Information")
        sub_tv.setTextColor(Color.rgb(234, 242, 255))
        sub_tv.setTextSize(14.0)
        sub_tv.setGravity(Gravity.CENTER)
        sub_tv.setPadding(0, 4, 0, 0)
        box.addView(sub_tv)
        root.addView(box, UiHelper.margin_params())

    def _render_cards(self):
        self.cards_container.removeAllViews()

        if self.feature_type in ("timetable", "announcements"):
            base_pairs = AppDataManager.get_items_for_day(self, self.feature_type, self.selected_day)
            if self.feature_type == "announcements" and self.selected_day == "All":
                # Sort today's announcements first, then weekday notices, then general week notices
                def sort_key(pair):
                    day_val = pair[1].get("day", "")
                    if day_val == self.today_name:
                        return 0
                    if day_val in WEEKDAYS:
                        return 1
                    return 2
                base_pairs.sort(key=sort_key)
        else:
            base_pairs = list(enumerate(AppDataManager.get_section_data(self, self.feature_type)))

        matching = []
        for idx, item in base_pairs:
            text_blob = (
                f"{item.get('title', '')} {item.get('line1', '')} "
                f"{item.get('line2', '')} {item.get('day', '')}"
            ).lower()
            if not self.filter_text or self.filter_text in text_blob:
                matching.append((idx, item))

        if not matching:
            empty = TextView(self)
            empty.setText("No classes or notices found for this selection.")
            empty.setTextSize(15.0)
            empty.setPadding(22, 30, 22, 30)
            empty.setGravity(Gravity.CENTER)
            self.cards_container.addView(empty)
            return

        for idx, item in matching:
            self._add_card(idx, item)

    def _add_card(self, index, item):
        card = LinearLayout(self)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setPadding(22, 18, 22, 18)

        item_day = item.get("day", "")
        is_today_item = item_day == self.today_name
        if is_today_item and self.feature_type == "announcements":
            card.setBackground(UiHelper.card(Color.rgb(255, 249, 235), 22))
        else:
            card.setBackground(UiHelper.card(Color.WHITE, 22))
        card.setElevation(6.0)

        prefix = "• "
        if self.feature_type == "timetable" and self.selected_day == "All" and item_day:
            prefix = f"[{item_day[:3]}] "
        elif self.feature_type == "announcements" and is_today_item:
            prefix = "📌 TODAY • "

        title_tv = TextView(self)
        title_tv.setText(f"{prefix}{item.get('title', '')}")
        title_tv.setTextSize(16.5)
        title_tv.setTextColor(UiHelper.BLUE_DARK)
        title_tv.setTypeface(None, Typeface.BOLD)
        card.addView(title_tv)

        l1 = item.get("line1", "")
        if l1:
            line1 = TextView(self)
            line1.setText(l1)
            line1.setTextSize(15.0)
            line1.setTextColor(UiHelper.TEXT)
            line1.setPadding(0, 4, 0, 2)
            card.addView(line1)

        l2 = item.get("line2", "")
        if l2:
            line2 = TextView(self)
            line2.setText(l2)
            line2.setTextSize(14.0)
            line2.setTextColor(Color.rgb(80, 95, 115))
            card.addView(line2)

        if self.feature_type == "languages":
            active_lang = AppDataManager.get_language(self)
            if f"Code: {active_lang}" in l2:
                title_tv.setText(f"✅ {item.get('title', '')} (Active)")

            def on_lang_tap(_v, meta=l2, ttl=item.get("title", "")):
                code = "kn" if "kn" in meta else ("hi" if "hi" in meta else "en")
                AppDataManager.set_language(self, code)
                Toast.makeText(self, f"Language switched to {ttl}", Toast.LENGTH_SHORT).show()
                self._render_cards()

            card.setOnClickListener(ClickProxy(on_lang_tap))

        elif self.feature_type in ("contact", "sos", "admissions"):
            self._attach_quick_contact_action(card, l1, l2)

        if self.is_admin:
            actions = LinearLayout(self)
            actions.setOrientation(LinearLayout.HORIZONTAL)
            actions.setPadding(0, 12, 0, 0)

            edit_btn = Button(self)
            edit_btn.setText("✏️ Edit")
            edit_btn.setTextSize(13.0)
            edit_btn.setAllCaps(False)
            edit_btn.setOnClickListener(ClickProxy(lambda _v, i=index, it=item: self._show_edit_dialog(i, it)))

            del_btn = Button(self)
            del_btn.setText("🗑️ Delete")
            del_btn.setTextSize(13.0)
            del_btn.setAllCaps(False)
            del_btn.setTextColor(Color.RED)
            del_btn.setOnClickListener(ClickProxy(lambda _v, i=index: self._show_delete_dialog(i)))

            actions.addView(edit_btn, LayoutParams(0, -2, 1.0))
            actions.addView(del_btn, LayoutParams(0, -2, 1.0))
            card.addView(actions)

        self.cards_container.addView(card, UiHelper.margin_params())

    def _attach_quick_contact_action(self, card, line1, line2):
        text_combined = f"{line1} {line2}"
        if "098806 22638" in text_combined:
            card.setOnClickListener(ClickProxy(lambda _v: UiHelper.open_dialer(self, "09880622638")))
        elif "Phone: 112" in text_combined:
            card.setOnClickListener(ClickProxy(lambda _v: UiHelper.open_dialer(self, "112")))
        elif "Phone: 108" in text_combined:
            card.setOnClickListener(ClickProxy(lambda _v: UiHelper.open_dialer(self, "108")))
        elif "1091" in text_combined:
            card.setOnClickListener(ClickProxy(lambda _v: UiHelper.open_dialer(self, "1091")))
        elif "ewsbmynk2020@gmail.com" in text_combined:
            card.setOnClickListener(ClickProxy(lambda _v: UiHelper.open_email(self, "ewsbmynk2020@gmail.com")))

    def _confirm_reset(self, _view):
        def do_reset(_d, _w):
            AppDataManager.reset_section(self, self.feature_type)
            Toast.makeText(self, "Section restored to defaults", Toast.LENGTH_SHORT).show()
            self._render_cards()

        (
            AlertDialogBuilder(self)
            .setTitle("↺ Reset Section")
            .setMessage(f"Restore {self.feature_title} back to default entries?")
            .setPositiveButton("Reset", DialogClickProxy(do_reset))
            .setNegativeButton("Cancel", None)
            .show()
        )

    def _build_day_spinner(self, default_day):
        choices = list(WEEKDAYS) if self.feature_type == "timetable" else ["All"] + list(WEEKDAYS)
        arr = jarray(JString)(choices)
        adapter = ArrayAdapter(self, AndroidRLayout.simple_spinner_item, arr)
        adapter.setDropDownViewResource(AndroidRLayout.simple_spinner_dropdown_item)
        spinner = Spinner(self)
        spinner.setAdapter(adapter)
        if default_day in choices:
            spinner.setSelection(choices.index(default_day))
        return spinner

    def _show_add_dialog(self):
        layout = LinearLayout(self)
        layout.setOrientation(LinearLayout.VERTICAL)
        layout.setPadding(32, 24, 32, 24)

        day_spinner = None
        if self.feature_type in ("timetable", "announcements"):
            default_day = self.selected_day if self.selected_day != "All" else (
                "Monday" if self.feature_type == "timetable" else "All"
            )
            day_spinner = self._build_day_spinner(default_day)
            layout.addView(UiHelper.label(self, "Day"))
            layout.addView(day_spinner)

        t_in = EditText(self)
        t_in.setHint("Time Slot / Title / Name")
        l1_in = EditText(self)
        l1_in.setHint("Subject & Faculty / Details (Line 1)")
        l2_in = EditText(self)
        l2_in.setHint("Room / Category / Info (Line 2)")
        for field in (t_in, l1_in, l2_in):
            layout.addView(field)

        def on_add(_d, _w):
            title = str(t_in.getText().toString()).strip()
            if not title:
                Toast.makeText(self, "Title cannot be empty", Toast.LENGTH_SHORT).show()
                return
            chosen_day = str(day_spinner.getSelectedItem()) if day_spinner is not None else ""
            AppDataManager.add_item(
                self,
                self.feature_type,
                {
                    "title": title,
                    "line1": str(l1_in.getText().toString()).strip(),
                    "line2": str(l2_in.getText().toString()).strip(),
                    "day": chosen_day,
                },
            )
            Toast.makeText(self, "Entry added successfully!", Toast.LENGTH_SHORT).show()
            self._render_cards()

        (
            AlertDialogBuilder(self)
            .setTitle(f"➕ Add New {self.feature_title}")
            .setView(layout)
            .setPositiveButton("Add Entry", DialogClickProxy(on_add))
            .setNegativeButton("Cancel", None)
            .show()
        )

    def _show_edit_dialog(self, index, item):
        layout = LinearLayout(self)
        layout.setOrientation(LinearLayout.VERTICAL)
        layout.setPadding(32, 24, 32, 24)

        day_spinner = None
        if self.feature_type in ("timetable", "announcements"):
            day_spinner = self._build_day_spinner(item.get("day", "Monday"))
            layout.addView(UiHelper.label(self, "Day"))
            layout.addView(day_spinner)

        t_in = EditText(self)
        t_in.setText(item.get("title", ""))
        l1_in = EditText(self)
        l1_in.setText(item.get("line1", ""))
        l2_in = EditText(self)
        l2_in.setText(item.get("line2", ""))
        for field in (t_in, l1_in, l2_in):
            layout.addView(field)

        def on_save(_d, _w):
            title = str(t_in.getText().toString()).strip()
            if not title:
                Toast.makeText(self, "Title cannot be empty", Toast.LENGTH_SHORT).show()
                return
            chosen_day = str(day_spinner.getSelectedItem()) if day_spinner is not None else item.get("day", "")
            AppDataManager.update_item(
                self,
                self.feature_type,
                index,
                {
                    "title": title,
                    "line1": str(l1_in.getText().toString()).strip(),
                    "line2": str(l2_in.getText().toString()).strip(),
                    "day": chosen_day,
                },
            )
            Toast.makeText(self, "Entry updated successfully!", Toast.LENGTH_SHORT).show()
            self._render_cards()

        (
            AlertDialogBuilder(self)
            .setTitle("✏️ Edit Entry")
            .setView(layout)
            .setPositiveButton("Save Changes", DialogClickProxy(on_save))
            .setNegativeButton("Cancel", None)
            .show()
        )

    def _show_delete_dialog(self, index):
        def on_delete(_d, _w):
            AppDataManager.delete_item(self, self.feature_type, index)
            Toast.makeText(self, "Entry deleted!", Toast.LENGTH_SHORT).show()
            self._render_cards()

        (
            AlertDialogBuilder(self)
            .setTitle("🗑️ Confirm Delete")
            .setMessage("Are you sure you want to delete this entry? Only Admin can perform this action.")
            .setPositiveButton("Delete", DialogClickProxy(on_delete))
            .setNegativeButton("Cancel", None)
            .show()
        )
