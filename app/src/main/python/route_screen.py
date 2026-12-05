"""RouteActivity implemented directly in Python via Chaquopy static_proxy."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jarray, jclass, jint, jvoid, static_proxy
from java.lang import String

from app_data_manager import AppDataManager
from campus_map_view import CampusMapWidget
from campus_repository import CampusRepository
from ui_helper import ClickProxy, ItemSelectedProxy, LocationListenerProxy, RunnableProxy, UiHelper

AndroidRLayout = jclass("android.R$layout")
ArrayAdapter = jclass("android.widget.ArrayAdapter")
Color = jclass("android.graphics.Color")
Context = jclass("android.content.Context")
Handler = jclass("android.os.Handler")
JString = jclass("java.lang.String")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
LocationManager = jclass("android.location.LocationManager")
Looper = jclass("android.os.Looper")
ManifestPermission = jclass("android.Manifest$permission")
PackageManager = jclass("android.content.pm.PackageManager")
Spinner = jclass("android.widget.Spinner")
TextView = jclass("android.widget.TextView")
Toast = jclass("android.widget.Toast")


class RouteActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Route Planner & Live Navigation activity written completely in Python."""

    PERMISSION_REQ_CODE = 102

    @constructor([])
    def __init__(self):
        super().__init__()
        self.from_spinner = None
        self.to_spinner = None
        self.map_widget = None
        self.result_card = None
        self.start_nav_btn = None
        self.location_manager = None
        self.loc_listener = LocationListenerProxy(self.on_location_changed)

        self.from_names = []
        self.to_names = []
        self.current_x = 45.0
        self.current_y = 90.0
        self.current_nearest_id = "main_gate"
        self.current_nearest_name = "Main Gate"

        self.last_route_text = ""
        self.is_navigating_live = False
        self.has_arrived = False
        self._last_from_pos = -1
        self._last_to_pos = -1
        self._ignore_spinner_events = True
        self.nav_handler = Handler(Looper.getMainLooper())
        self.anim_step_index = 0
        self.active_path_points = []
        self.nav_runnable = RunnableProxy(self._nav_step)

    def _make_adapter(self, items):
        arr = jarray(JString)(items)
        adapter = ArrayAdapter(self, AndroidRLayout.simple_spinner_item, arr)
        adapter.setDropDownViewResource(AndroidRLayout.simple_spinner_dropdown_item)
        return adapter

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)

        saved_x, saved_y, saved_id, saved_name = AppDataManager.get_live_position(self)
        self.current_x = saved_x
        self.current_y = saved_y
        self.current_nearest_id = saved_id
        self.current_nearest_name = saved_name

        screen = LinearLayout(self)
        screen.setOrientation(LinearLayout.VERTICAL)
        screen.setBackgroundColor(UiHelper.LIGHT_BG)
        screen.addView(UiHelper.toolbar(self, "Route Planner & Live GPS", True))

        selector = LinearLayout(self)
        selector.setOrientation(LinearLayout.VERTICAL)
        selector.setPadding(22, 18, 22, 18)
        selector.setBackground(UiHelper.gradient(Color.WHITE, Color.rgb(236, 246, 255), 26))
        selector.setElevation(8.0)

        self.from_names = CampusRepository.get_location_names_with_current()
        self.to_names = CampusRepository.get_location_names()

        self.from_spinner = Spinner(self)
        self.from_spinner.setAdapter(self._make_adapter(self.from_names))
        self.from_spinner.setBackground(UiHelper.outline(Color.WHITE, UiHelper.SKY, 18))

        self.to_spinner = Spinner(self)
        self.to_spinner.setAdapter(self._make_adapter(self.to_names))
        self.to_spinner.setBackground(UiHelper.outline(Color.WHITE, UiHelper.SKY, 18))

        field_lp = LayoutParams(-1, 76)
        field_lp.setMargins(0, 0, 0, 6)

        selector.addView(UiHelper.label(self, "From"))
        selector.addView(self.from_spinner, field_lp)
        selector.addView(UiHelper.label(self, "To"))
        selector.addView(self.to_spinner, field_lp)

        self.from_spinner.setSelection(0)
        intent = self.getIntent()
        did = intent.getStringExtra("destination_id")
        dn = intent.getStringExtra("destination_name")
        if did is not None:
            target_name = CampusRepository.get_by_id(str(did)).name
            if target_name in self.to_names:
                self.to_spinner.setSelection(self.to_names.index(target_name))
        elif dn is not None:
            resolved = CampusRepository.get_by_id(CampusRepository.id_by_name(str(dn))).name
            if resolved in self.to_names:
                self.to_spinner.setSelection(self.to_names.index(resolved))
        elif "Engineering Block" in self.to_names:
            self.to_spinner.setSelection(self.to_names.index("Engineering Block"))

        btn_row = LinearLayout(self)
        btn_row.setOrientation(LinearLayout.HORIZONTAL)

        find_btn = UiHelper.primary_button(self, "Find")
        swap_btn = UiHelper.primary_button(self, "⇅ Swap")
        swap_btn.setBackground(UiHelper.gradient(UiHelper.BLUE_DARK, UiHelper.BLUE, 20))
        share_btn = UiHelper.primary_button(self, "Share")
        share_btn.setBackground(UiHelper.gradient(UiHelper.INDIGO, UiHelper.PURPLE, 20))
        self.start_nav_btn = UiHelper.primary_button(self, "▶ Go")
        self.start_nav_btn.setBackground(UiHelper.gradient(Color.rgb(16, 124, 65), Color.rgb(38, 166, 91), 20))

        def btn_lp(weight):
            lp = LayoutParams(0 if weight > 0 else -2, -2, float(weight)) if weight > 0 else LayoutParams(-2, -2)
            lp.setMargins(5, 0, 5, 0)
            return lp

        btn_row.addView(find_btn, btn_lp(1.0))
        btn_row.addView(swap_btn, btn_lp(0.0))
        btn_row.addView(share_btn, btn_lp(0.0))
        btn_row.addView(self.start_nav_btn, btn_lp(1.0))
        selector.addView(btn_row, UiHelper.margin_params())
        screen.addView(selector, UiHelper.margin_params())

        self.map_widget = CampusMapWidget(self)
        screen.addView(self.map_widget.get_view(), LayoutParams(-1, 0, 1.0))

        self.result_card = TextView(self)
        self.result_card.setTextSize(14.5)
        self.result_card.setTextColor(UiHelper.TEXT)
        self.result_card.setPadding(22, 16, 22, 16)
        self.result_card.setBackground(UiHelper.card(Color.WHITE, 22))
        self.result_card.setElevation(8.0)
        screen.addView(self.result_card, UiHelper.margin_params())

        def on_find_click(_view):
            self.has_arrived = False
            self.stop_live_nav()
            self.show_route()

        def on_from_change(pos):
            if self._ignore_spinner_events or pos == self._last_from_pos:
                return
            self._last_from_pos = pos
            self.has_arrived = False
            self.stop_live_nav()
            self.show_route()

        def on_to_change(pos):
            if self._ignore_spinner_events or pos == self._last_to_pos:
                return
            self._last_to_pos = pos
            self.has_arrived = False
            self.stop_live_nav()
            self.show_route()

        find_btn.setOnClickListener(ClickProxy(on_find_click))
        swap_btn.setOnClickListener(ClickProxy(self._swap_locations))
        share_btn.setOnClickListener(ClickProxy(self._share_current_route))
        self.start_nav_btn.setOnClickListener(ClickProxy(self.toggle_live_navigation))

        self.from_spinner.setOnItemSelectedListener(ItemSelectedProxy(on_from_change))
        self.to_spinner.setOnItemSelectedListener(ItemSelectedProxy(on_to_change))

        screen.addView(UiHelper.bottom_nav(self, "route"))
        self.setContentView(screen)

        self._last_from_pos = int(self.from_spinner.getSelectedItemPosition())
        self._last_to_pos = int(self.to_spinner.getSelectedItemPosition())
        self._init_location_services()
        self.show_route()
        self.nav_handler.postDelayed(RunnableProxy(self._enable_spinner_events), 350)

    def _enable_spinner_events(self):
        self._ignore_spinner_events = False

    def _swap_locations(self, _view):
        self.has_arrived = False
        self.stop_live_nav()
        selected_from = str(self.from_spinner.getSelectedItem())
        if "Current Location" in selected_from:
            from_id = self.current_nearest_id
        else:
            from_id = CampusRepository.id_by_name(selected_from)

        to_id = CampusRepository.id_by_name(str(self.to_spinner.getSelectedItem()))

        new_from_name = CampusRepository.get_by_id(to_id).name
        new_to_name = CampusRepository.get_by_id(from_id).name
        self._ignore_spinner_events = True
        if new_from_name in self.from_names:
            self.from_spinner.setSelection(self.from_names.index(new_from_name))
        if new_to_name in self.to_names:
            self.to_spinner.setSelection(self.to_names.index(new_to_name))
        self._last_from_pos = int(self.from_spinner.getSelectedItemPosition())
        self._last_to_pos = int(self.to_spinner.getSelectedItemPosition())
        self.nav_handler.postDelayed(RunnableProxy(self._enable_spinner_events), 150)
        self.show_route()

    def _share_current_route(self, _view):
        if not self.last_route_text:
            Toast.makeText(self, "Please select a route first", Toast.LENGTH_SHORT).show()
            return
        UiHelper.share_text(self, f"EWSBM Campus Directions\n\n{self.last_route_text}")

    def show_route(self):
        selected_from = str(self.from_spinner.getSelectedItem())
        if "Current Location" in selected_from:
            from_id = self.current_nearest_id
            self.map_widget.set_live_location(
                float(self.current_x),
                float(self.current_y),
                f"Live: {self.current_nearest_name}",
            )
        else:
            from_id = CampusRepository.id_by_name(selected_from)
            loc = CampusRepository.get_by_id(from_id)
            self.map_widget.set_live_location(
                float(loc.x_percent),
                float(loc.y_percent),
                f"Start: {loc.name}",
            )

        to_id = CampusRepository.id_by_name(str(self.to_spinner.getSelectedItem()))
        if to_id != from_id:
            AppDataManager.record_recent_destination(self, to_id)

        route = CampusRepository.find_route(from_id, to_id)
        self.map_widget.set_route(route)

        raw_points = CampusRepository.get_route_drawing_points(route)
        self.active_path_points = CampusRepository.interpolate_navigation_points(raw_points)

        summary = CampusRepository.route_summary(route)
        directions = CampusRepository.build_directions(route)
        if "Current Location" in selected_from:
            header = f"📍 Navigating from Live Location ({self.current_nearest_name})\n\n"
        else:
            header = ""

        self.last_route_text = f"{header}{summary}\n\n{directions}"
        self.result_card.setText(self.last_route_text)

    def toggle_live_navigation(self, _view):
        if self.is_navigating_live:
            self.is_navigating_live = False
            self.nav_handler.removeCallbacks(self.nav_runnable)
            self.start_nav_btn.setText("▶ Resume")
            Toast.makeText(self, "Live Navigation Paused", Toast.LENGTH_SHORT).show()
        elif not self.has_arrived and 0 < self.anim_step_index < len(self.active_path_points):
            self.is_navigating_live = True
            self.start_nav_btn.setText("⏸ Pause")
            Toast.makeText(self, "Live Navigation Resumed", Toast.LENGTH_SHORT).show()
            self.nav_handler.post(self.nav_runnable)
        else:
            self.start_live_nav()

    def start_live_nav(self):
        self.show_route()
        if len(self.active_path_points) < 2:
            Toast.makeText(self, "Please select a different destination to navigate", Toast.LENGTH_SHORT).show()
            return
        self.has_arrived = False
        self.is_navigating_live = True
        self.anim_step_index = 0
        self.start_nav_btn.setText("⏸ Pause")
        Toast.makeText(self, "Live GPS Navigation Started", Toast.LENGTH_SHORT).show()
        self.nav_handler.post(self.nav_runnable)

    def _nav_step(self):
        if not self.is_navigating_live:
            return

        dest_name = str(self.to_spinner.getSelectedItem())
        total_steps = len(self.active_path_points)

        if self.anim_step_index >= total_steps:
            self.result_card.setText(f"🎉 Destination Reached!\nYou have arrived at {dest_name}.")
            self.start_nav_btn.setText("▶ Restart")
            self.is_navigating_live = False
            self.has_arrived = True
            return

        pt = self.active_path_points[self.anim_step_index]
        nearest = CampusRepository.get_nearest_location(pt[0], pt[1])
        self.map_widget.set_live_location(float(pt[0]), float(pt[1]), f"Navigating: Near {nearest.name}")

        percent_done = int(((self.anim_step_index + 1) / total_steps) * 100)
        self.result_card.setText(
            f"🧭 LIVE NAVIGATION ACTIVE ({percent_done}%)\n"
            f"📍 Following Route to {dest_name}\n"
            f"Current Waypoint: {nearest.name} ({self.anim_step_index + 1}/{total_steps})"
        )
        self.anim_step_index += 1
        self.nav_handler.postDelayed(self.nav_runnable, 280)

    def stop_live_nav(self):
        self.is_navigating_live = False
        self.anim_step_index = 0
        self.nav_handler.removeCallbacks(self.nav_runnable)
        if self.start_nav_btn is not None:
            self.start_nav_btn.setText("▶ Go")

    def _init_location_services(self):
        self.location_manager = self.getSystemService(Context.LOCATION_SERVICE)
        if self.checkSelfPermission(ManifestPermission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED:
            perms = jarray(JString)([
                ManifestPermission.ACCESS_FINE_LOCATION,
                ManifestPermission.ACCESS_COARSE_LOCATION,
            ])
            self.requestPermissions(perms, self.PERMISSION_REQ_CODE)
        else:
            self.start_location_updates()

    def start_location_updates(self):
        if self.location_manager is None:
            return
        if self.checkSelfPermission(ManifestPermission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED:
            try:
                if self.location_manager.isProviderEnabled(LocationManager.GPS_PROVIDER):
                    self.location_manager.requestLocationUpdates(LocationManager.GPS_PROVIDER, 2000, 2.0, self.loc_listener)
                if self.location_manager.isProviderEnabled(LocationManager.NETWORK_PROVIDER):
                    self.location_manager.requestLocationUpdates(LocationManager.NETWORK_PROVIDER, 2000, 2.0, self.loc_listener)
                last_gps = self.location_manager.getLastKnownLocation(LocationManager.GPS_PROVIDER)
                last_net = self.location_manager.getLastKnownLocation(LocationManager.NETWORK_PROVIDER)
                best = last_gps if last_gps is not None else last_net
                if best is not None:
                    self.on_location_changed(best)
            except Exception:
                pass

    def on_location_changed(self, location):
        if location is None:
            return
        lat = float(location.getLatitude())
        lng = float(location.getLongitude())
        if not CampusRepository.is_within_campus(lat, lng):
            return
        x_pct, y_pct = CampusRepository.map_gps_to_campus_percent(lat, lng)
        nearest = CampusRepository.get_nearest_location(x_pct, y_pct)

        prev_nearest = self.current_nearest_id
        self.current_x = x_pct
        self.current_y = y_pct
        self.current_nearest_id = nearest.id
        self.current_nearest_name = nearest.name
        AppDataManager.save_live_position(self, x_pct, y_pct, nearest.id, nearest.name)

        if not self.is_navigating_live and not self.has_arrived:
            if int(self.from_spinner.getSelectedItemPosition()) == 0 and nearest.id != prev_nearest:
                self.show_route()
            elif int(self.from_spinner.getSelectedItemPosition()) != 0:
                self.map_widget.set_live_location(float(x_pct), float(y_pct), f"Live: {nearest.name}")

    @Override(jvoid, [jint, jarray(String), jarray(jint)])
    def onRequestPermissionsResult(self, requestCode, permissions, grantResults):  # noqa: N802
        Activity.onRequestPermissionsResult(self, requestCode, permissions, grantResults)
        if int(requestCode) == self.PERMISSION_REQ_CODE:
            if len(grantResults) > 0 and int(grantResults[0]) == PackageManager.PERMISSION_GRANTED:
                self.start_location_updates()

    @Override(jvoid, [])
    def onResume(self):  # noqa: N802
        Activity.onResume(self)
        if self.map_widget is not None:
            self.map_widget.start_animation()
        if self.checkSelfPermission(ManifestPermission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED:
            self.start_location_updates()

    @Override(jvoid, [])
    def onPause(self):  # noqa: N802
        Activity.onPause(self)
        if self.map_widget is not None:
            self.map_widget.stop_animation()
        self.stop_live_nav()
        if self.location_manager is not None:
            try:
                self.location_manager.removeUpdates(self.loc_listener)
            except Exception:
                pass
