"""Pure-Python interactive campus map widget built on Android ImageView + Canvas."""

import math

from java import dynamic_proxy, jclass, jint

from campus_repository import CampusRepository
from ui_helper import RunnableProxy

Bitmap = jclass("android.graphics.Bitmap")
BitmapConfig = jclass("android.graphics.Bitmap$Config")
BitmapFactory = jclass("android.graphics.BitmapFactory")
Canvas = jclass("android.graphics.Canvas")
Color = jclass("android.graphics.Color")
Handler = jclass("android.os.Handler")
ImageView = jclass("android.widget.ImageView")
ImageViewScaleType = jclass("android.widget.ImageView$ScaleType")
Looper = jclass("android.os.Looper")
MotionEvent = jclass("android.view.MotionEvent")
Paint = jclass("android.graphics.Paint")
PaintAlign = jclass("android.graphics.Paint$Align")
PaintCap = jclass("android.graphics.Paint$Cap")
PaintJoin = jclass("android.graphics.Paint$Join")
PaintStyle = jclass("android.graphics.Paint$Style")
Path = jclass("android.graphics.Path")
RectF = jclass("android.graphics.RectF")
RDrawable = jclass("com.example.collegenavigation.R$drawable")
ViewOnTouchListener = jclass("android.view.View$OnTouchListener")


class TouchProxy(dynamic_proxy(ViewOnTouchListener)):
    """Bridge Android View.OnTouchListener events to Python."""

    def __init__(self, handler):
        super().__init__()
        self._handler = handler

    def onTouch(self, view, event):  # noqa: N802
        return bool(self._handler(view, event))


class CampusMapWidget:
    """Pure-Python ImageView widget that draws the campus map, routes, pins, and live GPS."""

    CANVAS_WIDTH = 888
    CANVAS_HEIGHT = 1024

    def __init__(self, context):
        self.view = ImageView(context)
        self.view.setScaleType(ImageViewScaleType.FIT_XY)

        raw_bitmap = BitmapFactory.decodeResource(context.getResources(), RDrawable.campus_map)
        if raw_bitmap is not None:
            self.base_bitmap = Bitmap.createScaledBitmap(raw_bitmap, self.CANVAS_WIDTH, self.CANVAS_HEIGHT, True)
        else:
            self.base_bitmap = None

        self.frame_bitmap = Bitmap.createBitmap(self.CANVAS_WIDTH, self.CANVAS_HEIGHT, BitmapConfig.ARGB_8888)
        self.static_bitmap = Bitmap.createBitmap(self.CANVAS_WIDTH, self.CANVAS_HEIGHT, BitmapConfig.ARGB_8888)
        self.canvas = Canvas(self.frame_bitmap)
        self.static_canvas = Canvas(self.static_bitmap)
        self.static_dirty = True
        self.view.setImageBitmap(self.frame_bitmap)

        self.marker_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.pin_label_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.pin_bg_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.route_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.route_shadow_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.pulse_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.live_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.live_text_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.live_bg_paint = Paint(Paint.ANTI_ALIAS_FLAG)
        self.beam_paint = Paint(Paint.ANTI_ALIAS_FLAG)

        self.pin_label_paint.setTextSize(20.0)
        self.pin_label_paint.setFakeBoldText(True)
        self.pin_label_paint.setTextAlign(PaintAlign.CENTER)
        self.pin_label_paint.setColor(jint(Color.rgb(9, 52, 112)))

        self.pin_bg_paint.setColor(jint(Color.argb(225, 255, 255, 255)))

        self.route_shadow_paint.setColor(jint(Color.WHITE))
        self.route_shadow_paint.setStrokeWidth(18.0)
        self.route_shadow_paint.setStyle(PaintStyle.STROKE)
        self.route_shadow_paint.setStrokeCap(PaintCap.ROUND)
        self.route_shadow_paint.setStrokeJoin(PaintJoin.ROUND)

        self.route_paint.setColor(jint(Color.rgb(26, 115, 232)))
        self.route_paint.setStrokeWidth(10.0)
        self.route_paint.setStyle(PaintStyle.STROKE)
        self.route_paint.setStrokeCap(PaintCap.ROUND)
        self.route_paint.setStrokeJoin(PaintJoin.ROUND)

        self.live_text_paint.setTextSize(20.0)
        self.live_text_paint.setFakeBoldText(True)
        self.live_text_paint.setTextAlign(PaintAlign.CENTER)

        self.beam_paint.setColor(jint(Color.argb(80, 26, 115, 232)))
        self.beam_paint.setStyle(PaintStyle.FILL)

        self.route = []
        self.active_category = "All"
        self.on_location_tap = None
        self.on_map_tap = None

        self.live_x = 45.0
        self.live_y = 90.0
        self.live_heading = 0.0
        self.live_visible = True
        self.live_label = "Live: Main Gate"
        self.pulse_radius = 18.0
        self.pulse_growing = True

        self.animating = False
        self.handler = Handler(Looper.getMainLooper())
        self.tick_runnable = RunnableProxy(self._tick_animation)

        self.view.setOnTouchListener(TouchProxy(self._on_touch))
        self.redraw()

    def get_view(self):
        """Return the underlying Android ImageView to attach into layouts."""
        return self.view

    def start_animation(self):
        """Start the pulsing live-beacon animation loop."""
        if not self.animating:
            self.animating = True
            self.handler.post(self.tick_runnable)

    def stop_animation(self):
        """Stop the pulsing animation loop when leaving the screen."""
        self.animating = False
        self.handler.removeCallbacks(self.tick_runnable)

    def _tick_animation(self):
        if not self.animating:
            return
        if self.pulse_growing:
            self.pulse_radius += 1.6
            if self.pulse_radius >= 40.0:
                self.pulse_growing = False
        else:
            self.pulse_radius -= 1.6
            if self.pulse_radius <= 18.0:
                self.pulse_growing = True
        self.redraw(rebuild_static=False)
        self.handler.postDelayed(self.tick_runnable, 110)

    def set_route(self, route):
        self.route = list(route) if route else []
        self.redraw(rebuild_static=True)

    def set_category_filter(self, category):
        self.active_category = category or "All"
        self.redraw(rebuild_static=True)

    def set_on_location_tap(self, callback):
        self.on_location_tap = callback

    def set_on_map_tap(self, callback):
        self.on_map_tap = callback

    def set_live_location(self, x_percent, y_percent, label):
        if x_percent != self.live_x or y_percent != self.live_y:
            dx = x_percent - self.live_x
            dy = y_percent - self.live_y
            if abs(dx) > 0.1 or abs(dy) > 0.1:
                self.live_heading = math.degrees(math.atan2(dy, dx)) + 90.0
        self.live_x = float(x_percent)
        self.live_y = float(y_percent)
        if label is not None:
            self.live_label = str(label)
        self.live_visible = True
        self.redraw()

    def _px(self, pct):
        return float(self.CANVAS_WIDTH) * pct / 100.0

    def _py(self, pct):
        return float(self.CANVAS_HEIGHT) * pct / 100.0

    def _rebuild_static_layer(self):
        """Draw the map image, road route, and pins once into static_bitmap."""
        if self.base_bitmap is not None:
            self.static_canvas.drawBitmap(self.base_bitmap, 0.0, 0.0, None)
        else:
            self.static_canvas.drawColor(jint(Color.WHITE))

        self._draw_route(self.static_canvas)
        self._draw_markers(self.static_canvas)
        self.static_dirty = False

    def redraw(self, rebuild_static=False):
        """Copy cached static map layer and draw the pulsing live beacon on top."""
        if rebuild_static or self.static_dirty:
            self._rebuild_static_layer()

        self.canvas.drawBitmap(self.static_bitmap, 0.0, 0.0, None)
        if self.live_visible:
            self._draw_live_location()

        self.view.invalidate()

    def _draw_markers(self, target_canvas):
        for loc in CampusRepository.get_locations(include_trees=False):
            is_match = self.active_category == "All" or loc.type == self.active_category
            x = self._px(loc.x_percent)
            y = self._py(loc.y_percent)

            if is_match:
                outer_r = 13.0 if self.active_category != "All" else 11.0
                inner_color = Color.rgb(255, 111, 0) if self.active_category != "All" else Color.rgb(16, 84, 158)
            else:
                outer_r = 8.0
                inner_color = Color.argb(120, 120, 130, 145)

            self.marker_paint.setColor(jint(Color.WHITE))
            target_canvas.drawCircle(x, y, outer_r, self.marker_paint)
            self.marker_paint.setColor(jint(inner_color))
            target_canvas.drawCircle(x, y, outer_r * 0.65, self.marker_paint)
            self.marker_paint.setColor(jint(Color.WHITE))
            target_canvas.drawCircle(x, y, 3.0, self.marker_paint)

            if is_match:
                label = loc.short_label()
                tw = float(self.pin_label_paint.measureText(label))
                left = max(8.0, min(self.CANVAS_WIDTH - tw - 20.0, x - tw / 2.0 - 8.0))
                right = left + tw + 16.0
                top = y + 15.0
                bottom = top + 28.0
                target_canvas.drawRoundRect(RectF(left, top, right, bottom), 9.0, 9.0, self.pin_bg_paint)
                target_canvas.drawText(label, (left + right) / 2.0, bottom - 7.0, self.pin_label_paint)

    def _draw_route(self, target_canvas):
        pts = CampusRepository.get_route_drawing_points(self.route)
        if len(pts) < 2:
            return

        path = Path()
        path.moveTo(self._px(pts[0][0]), self._py(pts[0][1]))
        for pt in pts[1:]:
            path.lineTo(self._px(pt[0]), self._py(pt[1]))

        target_canvas.drawPath(path, self.route_shadow_paint)
        target_canvas.drawPath(path, self.route_paint)

        dest = CampusRepository.get_by_id(self.route[-1])
        dx = self._px(dest.x_percent)
        dy = self._py(dest.y_percent)
        self.marker_paint.setColor(jint(Color.rgb(220, 53, 69)))
        target_canvas.drawCircle(dx, dy, 15.0, self.marker_paint)
        self.marker_paint.setColor(jint(Color.WHITE))
        target_canvas.drawCircle(dx, dy, 5.5, self.marker_paint)

    def _draw_live_location(self):
        x = self._px(self.live_x)
        y = self._py(self.live_y)

        # Directional cone
        self.canvas.save()
        self.canvas.rotate(float(self.live_heading), x, y)
        cone = Path()
        cone.moveTo(x, y)
        cone.lineTo(x - 24.0, y - 54.0)
        cone.lineTo(x + 24.0, y - 54.0)
        cone.close()
        self.canvas.drawPath(cone, self.beam_paint)
        self.canvas.restore()

        # Pulsing ring
        alpha = max(20, min(140, int(150 - (self.pulse_radius - 18.0) * 5)))
        self.pulse_paint.setColor(jint(Color.argb(alpha, 26, 115, 232)))
        self.canvas.drawCircle(x, y, float(self.pulse_radius), self.pulse_paint)

        # Live dot
        self.live_paint.setColor(jint(Color.WHITE))
        self.canvas.drawCircle(x, y, 15.0, self.live_paint)
        self.live_paint.setColor(jint(Color.rgb(26, 115, 232)))
        self.canvas.drawCircle(x, y, 11.0, self.live_paint)
        self.live_paint.setColor(jint(Color.WHITE))
        self.canvas.drawCircle(x, y, 4.5, self.live_paint)

        # Floating badge pill
        text = f"📍 {self.live_label or 'Live Location'}"
        text_width = float(self.live_text_paint.measureText(text))
        rect_left = x - text_width / 2.0 - 16.0
        rect_right = x + text_width / 2.0 + 16.0
        rect_bottom = y - 24.0
        rect_top = rect_bottom - 32.0

        if rect_left < 10.0:
            shift = 10.0 - rect_left
            rect_left += shift
            rect_right += shift
        if rect_right > self.CANVAS_WIDTH - 10.0:
            shift = rect_right - (self.CANVAS_WIDTH - 10.0)
            rect_left -= shift
            rect_right -= shift

        self.live_bg_paint.setColor(jint(Color.rgb(9, 52, 112)))
        self.canvas.drawRoundRect(RectF(rect_left, rect_top, rect_right, rect_bottom), 14.0, 14.0, self.live_bg_paint)

        self.live_text_paint.setColor(jint(Color.WHITE))
        self.canvas.drawText(text, (rect_left + rect_right) / 2.0, rect_bottom - 9.0, self.live_text_paint)

    def _on_touch(self, view, event):
        if int(event.getAction()) == MotionEvent.ACTION_UP:
            view_w = float(view.getWidth())
            view_h = float(view.getHeight())
            if view_w <= 0 or view_h <= 0:
                return True

            x_pct = max(0.0, min(100.0, (float(event.getX()) / view_w) * 100.0))
            y_pct = max(0.0, min(100.0, (float(event.getY()) / view_h) * 100.0))

            if self.on_map_tap is not None and self.on_map_tap(x_pct, y_pct):
                return True

            if self.on_location_tap is not None:
                tap_x = self._px(x_pct)
                tap_y = self._py(y_pct)
                best_loc = None
                best_dist = 70.0
                for loc in CampusRepository.get_locations(include_trees=False):
                    dx = tap_x - self._px(loc.x_percent)
                    dy = tap_y - self._py(loc.y_percent)
                    dist = math.hypot(dx, dy)
                    if dist < best_dist:
                        best_dist = dist
                        best_loc = loc
                if best_loc is not None:
                    self.on_location_tap(best_loc)
                    return True
        return True
