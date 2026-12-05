"""MapActivity implemented directly in Python via Chaquopy static_proxy."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jarray, jclass, jint, jvoid, static_proxy
from java.lang import String

from app_data_manager import AppDataManager
from campus_map_view import CampusMapWidget
from campus_repository import CampusRepository
from ui_helper import ClickProxy, LocationListenerProxy, PACKAGE_NAME, UiHelper

Button = jclass("android.widget.Button")
Color = jclass("android.graphics.Color")
Context = jclass("android.content.Context")
HorizontalScrollView = jclass("android.widget.HorizontalScrollView")
Intent = jclass("android.content.Intent")
JString = jclass("java.lang.String")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
LocationManager = jclass("android.location.LocationManager")
ManifestPermission = jclass("android.Manifest$permission")
PackageManager = jclass("android.content.pm.PackageManager")
TextView = jclass("android.widget.TextView")
Toast = jclass("android.widget.Toast")


class MapActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Interactive Campus Map activity written completely in Python."""

    PERMISSION_REQ_CODE = 101
    CATEGORIES = ["All", "Academic", "Food", "Utility", "Open Area"]

    @constructor([])
    def __init__(self):
        super().__init__()
        self.map_widget = None
        self.status_card = None
        self.sim_btn = None
        self.simulate_mode = False
        self.category_buttons = {}
        self.location_manager = None
        self.loc_listener = LocationListenerProxy(self.on_location_changed)

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)

        screen = LinearLayout(self)
        screen.setOrientation(LinearLayout.VERTICAL)
        screen.setBackgroundColor(UiHelper.LIGHT_BG)
        screen.addView(UiHelper.toolbar(self, "Campus Map", True))

        self.status_card = TextView(self)
        self.status_card.setPadding(20, 12, 20, 12)
        self.status_card.setTextSize(13.5)
        self.status_card.setTextColor(UiHelper.BLUE_DARK)
        self.status_card.setBackgroundColor(Color.WHITE)
        screen.addView(self.status_card)

        controls_scroll = HorizontalScrollView(self)
        controls_scroll.setHorizontalScrollBarEnabled(False)
        controls_row = LinearLayout(self)
        controls_row.setOrientation(LinearLayout.HORIZONTAL)
        controls_row.setPadding(12, 8, 12, 8)
        controls_scroll.addView(controls_row)

        self.sim_btn = Button(self)
        self.sim_btn.setText("📍 Tap Map = Move GPS")
        self.sim_btn.setTextSize(12.0)
        self.sim_btn.setAllCaps(False)
        self.sim_btn.setOnClickListener(ClickProxy(self._toggle_simulate_mode))
        self._style_chip(self.sim_btn, False)
        controls_row.addView(self.sim_btn, self._chip_lp())

        for cat in self.CATEGORIES:
            btn = Button(self)
            btn.setText(cat)
            btn.setTextSize(12.0)
            btn.setAllCaps(False)
            btn.setOnClickListener(ClickProxy(lambda _v, c=cat: self._select_category(c)))
            self._style_chip(btn, cat == "All")
            self.category_buttons[cat] = btn
            controls_row.addView(btn, self._chip_lp())

        screen.addView(controls_scroll)

        self.map_widget = CampusMapWidget(self)
        saved_x, saved_y, _saved_id, saved_name = AppDataManager.get_live_position(self)
        self.map_widget.set_live_location(float(saved_x), float(saved_y), f"Live: {saved_name}")
        self.status_card.setText(f"📍 Live Location: {saved_name} (Tap any pin for details)")

        def on_pin_tap(loc):
            from place_detail_screen import PlaceDetailActivity
            intent = Intent(self, PlaceDetailActivity)
            intent.putExtra("place_id", loc.id)
            self.startActivity(intent)

        def on_map_tap(x_pct, y_pct):
            if not self.simulate_mode:
                return False
            nearest = CampusRepository.get_nearest_location(x_pct, y_pct)
            AppDataManager.save_live_position(self, x_pct, y_pct, nearest.id, nearest.name)
            self.map_widget.set_live_location(float(x_pct), float(y_pct), f"Simulated: {nearest.name}")
            self.status_card.setText(f"📍 Simulated GPS • Near {nearest.name} (Ready for Route Planner)")
            return True

        self.map_widget.set_on_location_tap(on_pin_tap)
        self.map_widget.set_on_map_tap(on_map_tap)
        screen.addView(self.map_widget.get_view(), LayoutParams(-1, 0, 1.0))

        def open_route(_v):
            from route_screen import RouteActivity
            self.startActivity(Intent(self, RouteActivity))

        plan_btn = UiHelper.primary_button(self, "Plan Route From Current Location")
        plan_btn.setOnClickListener(ClickProxy(open_route))
        screen.addView(plan_btn, UiHelper.margin_params())
        screen.addView(UiHelper.bottom_nav(self, "map"))
        self.setContentView(screen)

        self._init_location_services()

    @staticmethod
    def _chip_lp():
        lp = LayoutParams(-2, -2)
        lp.setMargins(6, 2, 6, 2)
        return lp

    @staticmethod
    def _style_chip(btn, is_active):
        if is_active:
            btn.setBackground(UiHelper.gradient(UiHelper.BLUE, UiHelper.SKY, 30))
            btn.setTextColor(Color.WHITE)
        else:
            btn.setBackground(UiHelper.card(Color.WHITE, 30))
            btn.setTextColor(UiHelper.BLUE_DARK)
        btn.setPadding(22, 8, 22, 8)

    def _toggle_simulate_mode(self, _view):
        self.simulate_mode = not self.simulate_mode
        self._style_chip(self.sim_btn, self.simulate_mode)
        if self.simulate_mode:
            Toast.makeText(self, "Tap anywhere on the map to move your live GPS marker", Toast.LENGTH_SHORT).show()
        else:
            Toast.makeText(self, "Pin tap mode restored", Toast.LENGTH_SHORT).show()

    def _select_category(self, category):
        for cat_name, btn in self.category_buttons.items():
            self._style_chip(btn, cat_name == category)
        self.map_widget.set_category_filter(category)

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
        if location is None or self.simulate_mode:
            return
        lat = float(location.getLatitude())
        lng = float(location.getLongitude())
        if not CampusRepository.is_within_campus(lat, lng):
            _x, _y, _id, current_name = AppDataManager.get_live_position(self)
            self.status_card.setText(f"📍 Off-Campus GPS • Showing {current_name} (Use 'Tap Map = Move GPS' to test)")
            return
        x_pct, y_pct = CampusRepository.map_gps_to_campus_percent(lat, lng)
        nearest = CampusRepository.get_nearest_location(x_pct, y_pct)
        AppDataManager.save_live_position(self, x_pct, y_pct, nearest.id, nearest.name)
        self.map_widget.set_live_location(float(x_pct), float(y_pct), f"Live: {nearest.name}")
        self.status_card.setText(f"📍 Live GPS Active • Near {nearest.name} ({lat:.4f}, {lng:.4f})")

    @Override(jvoid, [jint, jarray(String), jarray(jint)])
    def onRequestPermissionsResult(self, requestCode, permissions, grantResults):  # noqa: N802
        Activity.onRequestPermissionsResult(self, requestCode, permissions, grantResults)
        if int(requestCode) == self.PERMISSION_REQ_CODE:
            if len(grantResults) > 0 and int(grantResults[0]) == PackageManager.PERMISSION_GRANTED:
                self.start_location_updates()
            else:
                self.status_card.setText("📍 Demo Mode: Use 'Tap Map = Move GPS' or tap pins for details")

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
        if self.location_manager is not None:
            try:
                self.location_manager.removeUpdates(self.loc_listener)
            except Exception:
                pass
