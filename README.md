# East-West College Navigation App (100% Python + Android)

A **100% Python** Android campus navigation application for **East-West School of Business Management (EWSBM)**. All source code—including the Android Activities, map rendering, Dijkstra routing, GPS handling, and Admin CMS—is written in beginner-friendly **Python 3.9** and packaged natively inside the **Android Studio / Gradle** project via **Chaquopy**.

## Key Features

- **Dijkstra Road-Constrained Routing** — Computes the shortest physical walking path along real campus roads, with estimated walking distance in meters, walking time, and compass turn-by-turn directions.
- **Interactive Campus Map & Live GPS** — Pure-Python `ImageView` + `Canvas` rendering (`campus_map.png`) with building name badges, category filter chips (`All`, `Academic`, `Food`, `Utility`, `Open Area`), pulsing GPS beacon with directional beam, and an indoor **Tap-Map GPS Simulator** for live demos.
- **Turn-by-Turn Live Navigation & Route Sharing** — Smooth interpolated step-by-step animation along road waypoints with progress percentage, Start/Pause/Swap controls, and Android system **Share Route** (`Intent.ACTION_SEND`).
- **Smart Unified Search, Favorites & Recents** — Instant search across campus buildings, service tiles, faculty, timetable, canteen, and events, plus one-tap **Favorites** bookmarking and automatic **Recent Destinations**.
- **13 Campus Service Modules + Admin CMS** — Timetable, Faculty Details, Announcements, Canteen Menu, Bus Tracking, Departments, Library, Emergency SOS, Events, Admissions, Multi-Language (`English`, `Kannada`, `Hindi`), Contact, and About App.
- **Role-Based Admin Access (`PIN: 2580`)** — Protected Add, Edit, Delete, and Reset operations backed by persistent Android `SharedPreferences`.
- **Real-World Mobile Intents** — One-tap phone dialing (`ACTION_DIAL`) for campus office & emergency helplines (`112`, `108`) and email launching (`ACTION_SENDTO`).

## Project Structure

```text
app/src/main/
├── python/                     # 100% Python application source code
│   ├── campus_location.py      # CampusLocation model & short map labels
│   ├── campus_repository.py    # Road graph, Dijkstra routing, GPS projection, directions
│   ├── app_data_manager.py     # SharedPreferences CRUD, Admin PIN, favorites, recents
│   ├── ui_helper.py            # Theme styling, Android UI builders, dial/share helpers
│   ├── campus_map_view.py      # Pure-Python Canvas rendering (pins, routes, live beacon)
│   ├── splash_screen.py        # SplashActivity (Chaquopy static_proxy)
│   ├── main_screen.py          # MainActivity (Chaquopy static_proxy)
│   ├── map_screen.py           # MapActivity (Chaquopy static_proxy)
│   ├── route_screen.py         # RouteActivity (Chaquopy static_proxy)
│   ├── feature_screen.py       # FeatureActivity (Chaquopy static_proxy)
│   └── place_detail_screen.py  # PlaceDetailActivity (Chaquopy static_proxy)
└── res/drawable/campus_map.png # Custom campus layout map
```

## How to Run

### 1. Run as Android App (Android Studio / Gradle)
1. Open this folder in **Android Studio**.
2. Click **Run ▶** on an Android device or emulator (same process as before).
   - Or build via terminal:
     ```bash
     ./gradlew assembleDebug
     ```

### 2. Run Python Unit Tests
```bash
python3 -m unittest discover -s tests -v
```
