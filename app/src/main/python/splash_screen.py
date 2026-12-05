"""SplashActivity implemented directly in Python via Chaquopy static_proxy."""

from android.app import Activity
from android.os import Bundle
from java import Override, constructor, jclass, jvoid, static_proxy

from ui_helper import PACKAGE_NAME, RunnableProxy, UiHelper

Color = jclass("android.graphics.Color")
Gravity = jclass("android.view.Gravity")
Handler = jclass("android.os.Handler")
ImageView = jclass("android.widget.ImageView")
Intent = jclass("android.content.Intent")
LinearLayout = jclass("android.widget.LinearLayout")
LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
Looper = jclass("android.os.Looper")
RDrawable = jclass("com.example.collegenavigation.R$drawable")
TextView = jclass("android.widget.TextView")
Typeface = jclass("android.graphics.Typeface")


class SplashActivity(static_proxy(Activity, package="com.example.collegenavigation")):
    """Launcher splash screen activity written completely in Python."""

    @constructor([])
    def __init__(self):
        super().__init__()

    @Override(jvoid, [Bundle])
    def onCreate(self, savedInstanceState):  # noqa: N802
        Activity.onCreate(self, savedInstanceState)

        root = LinearLayout(self)
        root.setOrientation(LinearLayout.VERTICAL)
        root.setGravity(Gravity.CENTER)
        root.setPadding(36, 36, 36, 36)
        root.setBackground(UiHelper.gradient(Color.rgb(11, 57, 115), Color.rgb(87, 24, 221), 0))

        icon = ImageView(self)
        icon.setImageResource(RDrawable.app_icon)
        icon_params = LayoutParams(170, 170)
        icon_params.setMargins(0, 0, 0, 28)
        root.addView(icon, icon_params)

        college = TextView(self)
        college.setText("East-West School of Business")
        college.setTextColor(Color.WHITE)
        college.setTextSize(25.0)
        college.setGravity(Gravity.CENTER)
        college.setTypeface(None, Typeface.BOLD)
        root.addView(college)

        app_tv = TextView(self)
        app_tv.setText("Navigator App")
        app_tv.setTextColor(Color.rgb(220, 235, 255))
        app_tv.setTextSize(18.0)
        app_tv.setGravity(Gravity.CENTER)
        app_tv.setPadding(0, 10, 0, 0)
        root.addView(app_tv)

        tagline = TextView(self)
        tagline.setText("Find your campus destination easily")
        tagline.setTextColor(Color.rgb(240, 245, 255))
        tagline.setTextSize(14.0)
        tagline.setGravity(Gravity.CENTER)
        tagline.setPadding(0, 40, 0, 0)
        root.addView(tagline)

        self.setContentView(root)

        def open_home():
            from main_screen import MainActivity
            self.startActivity(Intent(self, MainActivity))
            self.finish()

        Handler(Looper.getMainLooper()).postDelayed(RunnableProxy(open_home), 1500)
