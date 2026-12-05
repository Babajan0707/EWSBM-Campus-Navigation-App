"""PlaceDetailActivity implemented directly in Python via Chaquopy static_proxy."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jclass, jvoid, static_proxy

from app_data_manager import AppDataManager
from campus_repository import CampusRepository
from ui_helper import ClickProxy, PACKAGE_NAME, UiHelper

Color = jclass("android.graphics.Color")
Gravity = jclass("android.view.Gravity")
Intent = jclass("android.content.Intent")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
ScrollView = jclass("android.widget.ScrollView")
Space = jclass("android.widget.Space")
TextView = jclass("android.widget.TextView")
Toast = jclass("android.widget.Toast")
Typeface = jclass("android.graphics.Typeface")


class PlaceDetailActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Displays destination details, favorite bookmark toggle, and directions button."""

    @constructor([])
    def __init__(self):
        super().__init__()

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)

        raw_id = self.getIntent().getStringExtra("place_id")
        place_id = str(raw_id) if raw_id is not None else "main_gate"
        loc = CampusRepository.get_by_id(place_id)

        screen = LinearLayout(self)
        screen.setOrientation(LinearLayout.VERTICAL)
        screen.setBackgroundColor(UiHelper.LIGHT_BG)
        screen.addView(UiHelper.toolbar(self, "Destination Details", True))

        card = LinearLayout(self)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setGravity(Gravity.CENTER_HORIZONTAL)
        card.setPadding(28, 32, 28, 32)
        card.setBackground(UiHelper.card(Color.WHITE, 28))
        card.setElevation(8.0)

        icon = TextView(self)
        icon.setText("📍")
        icon.setTextSize(34.0)
        icon.setGravity(Gravity.CENTER)
        card.addView(icon)

        title = TextView(self)
        title.setText(loc.name)
        title.setTextSize(22.0)
        title.setTypeface(None, Typeface.BOLD)
        title.setTextColor(UiHelper.TEXT)
        title.setGravity(Gravity.CENTER)
        title.setPadding(0, 12, 0, 4)
        card.addView(title)

        category = TextView(self)
        category.setText(loc.type)
        category.setTextColor(UiHelper.BLUE)
        category.setTypeface(None, Typeface.BOLD)
        category.setGravity(Gravity.CENTER)
        card.addView(category)

        desc = TextView(self)
        desc.setText(f"\nDescription\n{loc.description}\n\nOpen Time\n{loc.open_hours}")
        desc.setTextSize(15.0)
        desc.setTextColor(Color.rgb(55, 70, 90))
        desc.setPadding(8, 18, 8, 18)
        card.addView(desc)

        def refresh_fav_button(btn):
            if AppDataManager.is_favorite(self, loc.id):
                btn.setText("⭐ Saved in Favorites (Tap to Remove)")
                btn.setBackground(UiHelper.gradient(UiHelper.ORANGE, Color.rgb(230, 110, 20), 20))
            else:
                btn.setText("☆ Save to Favorites")
                btn.setBackground(UiHelper.gradient(UiHelper.BLUE_DARK, UiHelper.BLUE, 20))

        fav_btn = UiHelper.primary_button(self, "☆ Save to Favorites")
        refresh_fav_button(fav_btn)

        def on_fav_click(_view):
            saved = AppDataManager.toggle_favorite(self, loc.id)
            refresh_fav_button(fav_btn)
            msg = f"Saved {loc.name} to Favorites" if saved else f"Removed {loc.name} from Favorites"
            Toast.makeText(self, msg, Toast.LENGTH_SHORT).show()

        fav_btn.setOnClickListener(ClickProxy(on_fav_click))
        card.addView(fav_btn, UiHelper.margin_params())

        def on_directions_click(_view):
            from route_screen import RouteActivity
            intent = Intent(self, RouteActivity)
            intent.putExtra("destination_id", loc.id)
            self.startActivity(intent)

        nav_btn = UiHelper.primary_button(self, "Get Directions")
        nav_btn.setOnClickListener(ClickProxy(on_directions_click))
        card.addView(nav_btn, UiHelper.margin_params())

        scroll = ScrollView(self)
        container = LinearLayout(self)
        container.setOrientation(LinearLayout.VERTICAL)
        container.setPadding(0, 12, 0, 12)
        container.addView(card, UiHelper.margin_params())
        scroll.addView(container)
        screen.addView(scroll, LayoutParams(-1, 0, 1.0))
        screen.addView(UiHelper.bottom_nav(self, "map"))
        self.setContentView(screen)
