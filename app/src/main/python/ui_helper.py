"""Shared Android UI builders, interface proxies, theme colors, and system intents."""

from java import dynamic_proxy, jarray, jclass, jint

from app_data_manager import AppDataManager

AlertDialogBuilder = jclass("android.app.AlertDialog$Builder")
Button = jclass("android.widget.Button")
Color = jclass("android.graphics.Color")
DialogOnClickListener = jclass("android.content.DialogInterface$OnClickListener")
EditText = jclass("android.widget.EditText")
GradientDrawable = jclass("android.graphics.drawable.GradientDrawable")
GradientOrientation = jclass("android.graphics.drawable.GradientDrawable$Orientation")
Gravity = jclass("android.view.Gravity")
InputType = jclass("android.text.InputType")
Intent = jclass("android.content.Intent")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
LocationListener = jclass("android.location.LocationListener")
OnItemSelectedListener = jclass("android.widget.AdapterView$OnItemSelectedListener")
Runnable = jclass("java.lang.Runnable")
TextView = jclass("android.widget.TextView")
TextWatcher = jclass("android.text.TextWatcher")
Toast = jclass("android.widget.Toast")
Typeface = jclass("android.graphics.Typeface")
Uri = jclass("android.net.Uri")
ViewOnClickListener = jclass("android.view.View$OnClickListener")

PACKAGE_NAME = "com.example.collegenavigation"


class ClickProxy(dynamic_proxy(ViewOnClickListener)):
    """Connects a Python function to an Android button/view click."""

    def __init__(self, handler):
        super().__init__()
        self._handler = handler

    def onClick(self, view):  # noqa: N802
        self._handler(view)


class DialogClickProxy(dynamic_proxy(DialogOnClickListener)):
    """Connects a Python function to an Android AlertDialog button."""

    def __init__(self, handler):
        super().__init__()
        self._handler = handler

    def onClick(self, dialog, which):  # noqa: N802
        self._handler(dialog, which)


class RunnableProxy(dynamic_proxy(Runnable)):
    """Connects a Python function to an Android Handler Runnable."""

    def __init__(self, handler):
        super().__init__()
        self._handler = handler

    def run(self):
        self._handler()


class LocationListenerProxy(dynamic_proxy(LocationListener)):
    """Connects GPS location updates from Android LocationManager to Python."""

    def __init__(self, on_change):
        super().__init__()
        self._on_change = on_change

    def onLocationChanged(self, location_or_list):  # noqa: N802
        if location_or_list is None:
            return
        # Android API 31+ delivers batched List<Location> to onLocationChanged(List)
        if hasattr(location_or_list, "size") and hasattr(location_or_list, "get"):
            count = int(location_or_list.size())
            if count > 0:
                self._on_change(location_or_list.get(count - 1))
        else:
            self._on_change(location_or_list)

    def onStatusChanged(self, provider, status, extras):  # noqa: N802
        pass

    def onProviderEnabled(self, provider):  # noqa: N802
        pass

    def onProviderDisabled(self, provider):  # noqa: N802
        pass


class ItemSelectedProxy(dynamic_proxy(OnItemSelectedListener)):
    """Connects Android Spinner selection events to Python."""

    def __init__(self, on_select):
        super().__init__()
        self._on_select = on_select

    def onItemSelected(self, parent, view, position, row_id):  # noqa: N802
        self._on_select(int(position))

    def onNothingSelected(self, parent):  # noqa: N802
        pass


class TextWatcherProxy(dynamic_proxy(TextWatcher)):
    """Connects live EditText typing events to Python search/filter functions."""

    def __init__(self, on_change):
        super().__init__()
        self._on_change = on_change

    def beforeTextChanged(self, s, start, count, after):  # noqa: N802
        pass

    def onTextChanged(self, s, start, before, count):  # noqa: N802
        text = str(s.toString()) if s is not None else ""
        self._on_change(text)

    def afterTextChanged(self, s):  # noqa: N802
        pass


class UiHelper:
    """Reusable UI components, color constants, and real-world Android intent helpers."""

    BLUE = Color.rgb(16, 84, 158)
    BLUE_DARK = Color.rgb(9, 52, 112)
    SKY = Color.rgb(42, 134, 230)
    PURPLE = Color.rgb(101, 45, 230)
    ORANGE = Color.rgb(255, 142, 38)
    GREEN = Color.rgb(38, 166, 91)
    RED = Color.rgb(235, 87, 87)
    TEAL = Color.rgb(0, 150, 136)
    PINK = Color.rgb(225, 72, 150)
    INDIGO = Color.rgb(63, 81, 181)
    LIGHT_BG = Color.rgb(229, 237, 248)
    TEXT = Color.rgb(29, 39, 55)

    @staticmethod
    def dp(activity, value):
        density = float(activity.getResources().getDisplayMetrics().density)
        return int(value * density + 0.5)

    @staticmethod
    def card(color, radius):
        gd = GradientDrawable()
        gd.setColor(int(color))
        gd.setCornerRadius(float(radius))
        gd.setStroke(2, Color.rgb(213, 224, 238))
        return gd

    @staticmethod
    def outline(fill, stroke, radius):
        gd = GradientDrawable()
        gd.setColor(int(fill))
        gd.setStroke(3, int(stroke))
        gd.setCornerRadius(float(radius))
        return gd

    @staticmethod
    def gradient(start_color, end_color, radius):
        colors = jarray(jint)([int(start_color), int(end_color)])
        gd = GradientDrawable(GradientOrientation.TL_BR, colors)
        gd.setCornerRadius(float(radius))
        return gd

    @staticmethod
    def _darken(color):
        # Extract 8-bit RGB channels from ARGB color int directly to avoid Color.red(long) overload
        argb = int(color)
        r = max(0, int(((argb >> 16) & 0xFF) * 0.65))
        g = max(0, int(((argb >> 8) & 0xFF) * 0.65))
        b = max(0, int((argb & 0xFF) * 0.65))
        return Color.rgb(r, g, b)

    @classmethod
    def toolbar(cls, activity, title, show_back=True):
        tv = TextView(activity)
        if show_back:
            tv.setText(f"‹   {title}")
            tv.setGravity(Gravity.CENTER_VERTICAL)
            tv.setOnClickListener(ClickProxy(lambda _v: activity.finish()))
        else:
            tv.setText(title)
            tv.setGravity(Gravity.CENTER)
        tv.setTextSize(21.0)
        tv.setTextColor(Color.WHITE)
        tv.setTypeface(None, Typeface.BOLD)
        tv.setPadding(22, 20, 22, 20)
        tv.setBackground(cls.gradient(cls.BLUE_DARK, cls.BLUE, 0))
        tv.setElevation(10.0)
        return tv

    @classmethod
    def primary_button(cls, activity, text):
        btn = Button(activity)
        btn.setText(text)
        btn.setAllCaps(False)
        btn.setTextSize(15.5)
        btn.setTypeface(None, Typeface.BOLD)
        btn.setTextColor(Color.WHITE)
        btn.setPadding(18, 12, 18, 12)
        btn.setBackground(cls.gradient(cls.BLUE, cls.SKY, 20))
        btn.setElevation(8.0)
        return btn

    @classmethod
    def feature_tile(cls, activity, icon, title, color):
        tv = TextView(activity)
        tv.setText(icon)
        tv.setTextSize(44.0)
        tv.setIncludeFontPadding(True)
        tv.setGravity(Gravity.CENTER)
        tv.setTextColor(Color.WHITE)
        tv.setPadding(cls.dp(activity, 12), cls.dp(activity, 24), cls.dp(activity, 12), cls.dp(activity, 24))
        tv.setBackground(cls.gradient(cls._darken(color), color, cls.dp(activity, 24)))
        tv.setElevation(float(cls.dp(activity, 6)))
        tv.setContentDescription(title)
        return tv

    @classmethod
    def feature_label(cls, activity, title):
        tv = TextView(activity)
        tv.setText(title)
        tv.setGravity(Gravity.CENTER)
        tv.setTextColor(cls.BLUE_DARK)
        tv.setTextSize(15.0)
        tv.setTypeface(None, Typeface.BOLD)
        tv.setSingleLine(True)
        tv.setPadding(cls.dp(activity, 2), cls.dp(activity, 8), cls.dp(activity, 2), cls.dp(activity, 6))
        return tv

    @classmethod
    def coming_card(cls, activity, title, body, icon):
        tv = TextView(activity)
        tv.setText(f"{icon}  {title}\n{body}")
        tv.setTextSize(15.0)
        tv.setTextColor(cls.TEXT)
        tv.setPadding(22, 18, 22, 18)
        tv.setBackground(cls.card(Color.WHITE, 22))
        tv.setElevation(5.0)
        return tv

    @classmethod
    def label(cls, activity, text):
        tv = TextView(activity)
        tv.setText(text)
        tv.setTextSize(15.0)
        tv.setTypeface(None, Typeface.BOLD)
        tv.setTextColor(cls.BLUE_DARK)
        tv.setPadding(4, 10, 4, 5)
        return tv

    @staticmethod
    def margin_params():
        lp = LayoutParams(-1, -2)
        lp.setMargins(18, 9, 18, 9)
        return lp

    @classmethod
    def icon_half_params(cls, activity, left, right):
        lp = LayoutParams(0, cls.dp(activity, 225), 1.0)
        lp.setMargins(cls.dp(activity, left), cls.dp(activity, 12), cls.dp(activity, right), cls.dp(activity, 12))
        return lp

    @staticmethod
    def open_dialer(activity, phone_number):
        """Launch Android Phone Dialer without needing CALL_PHONE permission."""
        try:
            clean = "".join(ch for ch in phone_number if ch.isdigit() or ch == "+")
            intent = Intent(Intent.ACTION_DIAL, Uri.parse(f"tel:{clean}"))
            activity.startActivity(intent)
        except Exception:
            Toast.makeText(activity, f"Phone: {phone_number}", Toast.LENGTH_SHORT).show()

    @staticmethod
    def open_email(activity, email_address):
        """Launch Android Email app addressed to email_address."""
        try:
            intent = Intent(Intent.ACTION_SENDTO, Uri.parse(f"mailto:{email_address}"))
            activity.startActivity(intent)
        except Exception:
            Toast.makeText(activity, f"Email: {email_address}", Toast.LENGTH_SHORT).show()

    @staticmethod
    def share_text(activity, text, chooser_title="Share Campus Route"):
        """Share plain text using Android's system share sheet."""
        try:
            intent = Intent(Intent.ACTION_SEND)
            intent.setType("text/plain")
            intent.putExtra(Intent.EXTRA_TEXT, str(text))
            activity.startActivity(Intent.createChooser(intent, chooser_title))
        except Exception:
            Toast.makeText(activity, "Unable to open share menu", Toast.LENGTH_SHORT).show()

    @classmethod
    def show_admin_login_dialog(cls, activity, on_success=None):
        """Show Admin PIN login or logout dialog."""
        if AppDataManager.is_admin(activity):
            def do_logout(_dialog, _which):
                AppDataManager.set_admin(activity, False)
                Toast.makeText(activity, "Logged out of Admin mode", Toast.LENGTH_SHORT).show()
                if on_success:
                    on_success()

            (
                AlertDialogBuilder(activity)
                .setTitle("Admin Mode Active")
                .setMessage("You are currently logged in as Admin. Would you like to log out?")
                .setPositiveButton("Log Out", DialogClickProxy(do_logout))
                .setNegativeButton("Keep Active", None)
                .show()
            )
            return

        pin_input = EditText(activity)
        pin_input.setHint("Enter Admin PIN")
        pin_input.setInputType(InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_VARIATION_PASSWORD)
        pin_input.setPadding(32, 24, 32, 24)

        def do_login(_dialog, _which):
            pin = str(pin_input.getText().toString())
            if AppDataManager.verify_admin_pin(pin):
                AppDataManager.set_admin(activity, True)
                Toast.makeText(
                    activity,
                    "🔑 Admin Access Granted! You can now edit all sections.",
                    Toast.LENGTH_LONG,
                ).show()
                if on_success:
                    on_success()
            else:
                Toast.makeText(activity, "❌ Incorrect Admin PIN", Toast.LENGTH_SHORT).show()

        (
            AlertDialogBuilder(activity)
            .setTitle("🔑 Admin Login")
            .setMessage("Enter the 4-digit Admin PIN to manage timetable, faculty, and campus data:")
            .setView(pin_input)
            .setPositiveButton("Login", DialogClickProxy(do_login))
            .setNegativeButton("Cancel", None)
            .show()
        )

    @classmethod
    def bottom_nav(cls, activity, selected):
        """Build the 4-tab bottom navigation bar with multi-language labels."""
        nav = LinearLayout(activity)
        nav.setOrientation(LinearLayout.HORIZONTAL)
        nav.setGravity(Gravity.CENTER)
        nav.setPadding(10, 8, 10, 8)
        nav.setBackgroundColor(Color.WHITE)
        nav.setElevation(16.0)

        lang = AppDataManager.get_language(activity)
        tab_labels = {
            "en": ("⌂\nHome", "🗺\nMap", "↱\nRoute", "🆘\nHelp"),
            "kn": ("⌂\nಮುಖಪುಟ", "🗺\nನಕ್ಷೆ", "↱\nಮಾರ್ಗ", "🆘\nಸಹಾಯ"),
            "hi": ("⌂\nहोम", "🗺\nमानचित्र", "↱\nमार्ग", "🆘\nमदद"),
        }.get(lang, ("⌂\nHome", "🗺\nMap", "↱\nRoute", "🆘\nHelp"))

        home_btn = cls._nav_item(activity, tab_labels[0], selected == "home")
        map_btn = cls._nav_item(activity, tab_labels[1], selected == "map")
        route_btn = cls._nav_item(activity, tab_labels[2], selected == "route")
        help_btn = cls._nav_item(activity, tab_labels[3], selected == "help")

        def go_home(_v):
            if selected != "home":
                from main_screen import MainActivity
                intent = Intent(activity, MainActivity)
                intent.setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP)
                activity.startActivity(intent)
                activity.finish()

        def go_map(_v):
            if selected != "map":
                from map_screen import MapActivity
                intent = Intent(activity, MapActivity)
                intent.setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP)
                activity.startActivity(intent)
                if selected != "home":
                    activity.finish()

        def go_route(_v):
            if selected != "route":
                from route_screen import RouteActivity
                intent = Intent(activity, RouteActivity)
                intent.setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP)
                activity.startActivity(intent)
                if selected != "home":
                    activity.finish()

        def go_help(_v):
            if selected != "help":
                from feature_screen import FeatureActivity
                intent = Intent(activity, FeatureActivity)
                intent.setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP)
                intent.putExtra("feature_type", "sos")
                intent.putExtra("feature_title", "Emergency SOS")
                activity.startActivity(intent)
                if selected != "home":
                    activity.finish()

        home_btn.setOnClickListener(ClickProxy(go_home))
        map_btn.setOnClickListener(ClickProxy(go_map))
        route_btn.setOnClickListener(ClickProxy(go_route))
        help_btn.setOnClickListener(ClickProxy(go_help))

        for btn in (home_btn, map_btn, route_btn, help_btn):
            lp = LayoutParams(0, -2, 1.0)
            lp.setMargins(4, 0, 4, 0)
            nav.addView(btn, lp)
        return nav

    @classmethod
    def _nav_item(cls, activity, text, is_selected):
        tv = TextView(activity)
        tv.setText(text)
        tv.setGravity(Gravity.CENTER)
        tv.setTextSize(12.0)
        tv.setTypeface(None, Typeface.BOLD if is_selected else Typeface.NORMAL)
        tv.setTextColor(Color.WHITE if is_selected else cls.BLUE_DARK)
        tv.setPadding(4, 8, 4, 8)
        if is_selected:
            tv.setBackground(cls.gradient(cls.BLUE, cls.SKY, 25))
        else:
            tv.setBackground(cls.card(Color.WHITE, 25))
        return tv
