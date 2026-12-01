# Changelog

All notable changes to myTk are documented here.

## [Unreleased]
### Changed
- **`TabularData.load_tabular_data` reads the first row as column names by default** (new `header_row=0` parameter). Pass `header_row=None` for a file without a header row, as `pydatagraph_app` now does. `load_dataframe_from_tabular_data` keeps `header_row=None` as its default.

### Fixed
- CSV files are split on commas when the first line contains one (values may then contain spaces, and spaces around commas are ignored), and on runs of whitespace otherwise. The previous separator, `[\s+,]`, split `1.5e+03` at the `+`, made an empty column for every double space, and cut values such as `Laser 1` in two.
- `Image` with `is_rescalable` measured the wrong grid cell (row and column were swapped in `grid_bbox`), so it only scaled correctly when placed where row equals column.
- `Image` no longer crashes when scaling rounds a dimension down to 0 pixels.
- `Image.displayed_width` and `displayed_height` returned bound methods instead of numbers.
- `Dialog.showprogress` showed an error dialog without a message; it now shows an info `SimpleDialog` with the message.
- A `Dialog` with an empty body no longer fails when laying out its buttons (`columnspan=0`).
- `URLLabel` passed itself as the label text.
- The error printed when a function scheduled on the main thread fails now names the function and its arguments.
- `TabularData.set_records_from_dataframe` failed on DataFrames with non-string column names (for example after `load_tabular_data` without a header).
- Replacing `Figure.figure` called `Figure.close()`, which does not exist in matplotlib; the old figure is now closed with `pyplot.close`.

## [1.10.0]
### Changed
- **Simple requests are now answered before a widget is placed.** myTk creates the Tk widget on placement (`grid_into`, `pack_into`, `place_into`); until now, reading or setting a state before that raised an exception. States (`is_disabled`, `is_enabled`, `is_selected`, `Button.is_default`) and options (`width`, `height`, `Slider.minimum`/`maximum`, `IntEntry.minimum`/`maximum`/`increment`, `Entry.character_width`, `Box.label`) set before placement are remembered and applied when the widget is created. Once the widget exists it remains the single source of truth.
- **Every widget creates its `value_variable` in its constructor.** `Button`, `Checkbox`, `PopupMenu`, `ProgressBar`, `BooleanIndicator`, `Level` and `LabelledEntry` used to create it on placement, so a binding made earlier was silently dead. Bindings (`bind_property_to_widget_value`, `bind_properties`) can now be made before or after placement, including bindings on `is_enabled`/`is_selected`.
- **Placing a widget twice raises `RuntimeError`** instead of silently creating a second Tk widget. A widget whose Tk widget was destroyed can be placed again (this also makes `Dialog.run()` usable more than once on the same object).
- `has_focus` returns `False` before placement; setting it before placement raises `WidgetNotYetCreatedError`.
- `bind_property_to_widget_value` binds the widget's `value` (as its name says) when the widget is `ValueCapable`, and its `value_variable` otherwise. The result is the same, except that a value the widget cannot hold (a `Slider` or `IntEntry` out of range) is brought back within range and the bound property follows, instead of the two silently disagreeing.
- A `Slider` delegate (`value_updated`) is now also called when the user moves the slider; it was only called when `value` was assigned from code.

### Added
- `mytk.base.WidgetOption` and `mytk.base.WidgetState`, the two descriptors that implement the behaviour above; use them in your own widgets instead of hand-written `if self.widget is None` properties.
- `mytk.base.WidgetNotYetCreatedError` (a `RuntimeError`) for requests that genuinely need the Tk widget. `TableView.WidgetNotYetCreatedError` is now the same class.
- `Base.attach_value_variable_to_widget()`, the call a `create_widget` makes to connect the widget's own `value_variable` to the Tk widget. It replaces the less explicit `self.bind_variable(self.value_variable)` / `self.bind_textvariable(self.value_variable)`; a widget class says which Tk option it uses with the class attribute `value_variable_option` (`"variable"` by default, `"textvariable"` for text widgets). `bind_variable(variable)` and `bind_textvariable(variable)` are unchanged and remain the way to make a widget use a variable created elsewhere.
- **`ValueCapable`, a mixin that gathers the `value` / `value_variable` mechanism in one place** (`mytk/valuecapable.py`). It provides the `value` property, one hook to keep the value valid (`sanitize_value`) and one hook to react when it changes (`value_did_change`). A widget creates its Tk variable and hands it over with `self.use_value_variable(DoubleVar(value=0))` in its constructor, and connects it to the Tk widget with `attach_value_variable_to_widget()` in `create_widget`. `Checkbox`, `PopupMenu`, `Slider`, `Entry`, `IntEntry`, `LabelledEntry`, `Label`, `NumericIndicator`, `BooleanIndicator`, `Level` and `ProgressBar` now use it instead of their own copies.
- **`value` exists on every one of those widgets** (new on `Label`, `LabelledEntry`, `NumericIndicator`, `BooleanIndicator` and `Level`), and **`value` can be observed and bound directly**: `model.bind_properties("threshold", slider, "value")`. Observers are notified exactly once whether the program or the user changed the value. `value_variable` and `bind_property_to_widget_value` are unchanged.
- `NumericIndicator(value=...)` now sets the initial value (the argument was ignored).
- **One rule for the two names**: `value` is what you read, write, observe and bind; `value_variable` is the Tk object, only needed to connect it to the Tk widget (`attach_value_variable_to_widget`) or to share it between widgets (`use_value_variable`, `bind_variable`). The example apps now bind `value`.
- `Base.view_for(widget)` returns the myTk object that owns a given Tk widget (or `None`), and `App.widget_hierarchy(widget=None)` returns the Tk widget tree as a nested dict (`class`, `name`, `path`, `children`), from the app root by default.

### Migration
- Code that relied on an exception when touching `is_disabled`/`is_selected` before placement no longer gets one.
- A widget subclass that overrides `create_widget` needs no change. Code that called `create_widget` directly to place a widget should use `grid_into`/`pack_into`/`place_into`.

## [1.8.0]
### Added
- **Network discovery for remote apps (mDNS/Bonjour), so ports no longer need
  to be hard-coded.** A `RemoteControllable` app can publish itself on the
  local network with `app.advertise_remote()`, which starts the remote server
  on an OS-picked free port (`port=0`) and announces it over mDNS. The app's
  `app_name` becomes the service instance name and is placed in the TXT record.
- **`mytk.discover(app_name=None, service_type="_mytk._tcp.local.", timeout=3.0)`**
  finds an advertised server on the network and returns a proxy via the existing
  `connect()` (so `RemoteAppMismatch` verification still applies). `app_name`
  filters by the advertised identity.
- **`mytk-remote --discover`** locates the server over mDNS instead of using
  `--host`/`--port`; `--app-name` selects which advertised app to use, and
  `--service-type`/`--timeout` tune the browse. Explicit `--host`/`--port`
  behavior is unchanged.
- **`mytk.browse(service_type="_mytk._tcp.local.", timeout=3.0)` and
  `mytk-remote --browse`** list *every* myTk app advertised on the local
  network (name and address) without connecting to any of them — handy for
  seeing what is running before targeting one with `--discover --app-name`.
- New optional dependency extra `mytk[remote]` (installs `zeroconf`). As with
  other optional features, `zeroconf` is also installed on demand at first use
  of `advertise_remote()`; `discover()` imports it directly and raises a clear
  `ImportError` if missing (a client is often a plain script with no Tk root).
- **The remote command-line client is now the `mytk` command**, replacing the
  short-lived `mytk-remote` console script (introduced in 1.7.0, now removed —
  use `mytk`, or `python -m mytk --remote`). Use it to probe, `--list`,
  `--browse`, `--discover` and drive any RemoteControllable app.

## [1.7.1]
### Changed
- **`start_remote()` now auto-registers `@remote_command` methods**, so you no
  longer need to call `register_remote_commands()` yourself — tagged methods
  just work. The explicit call remains available and idempotent. `@remote_command`
  is now the primary way to expose methods; `app.remote(...)` is documented as
  the low-level primitive it builds on (still available for free functions or
  dynamic registration).

## [1.7.0]
### Added
- **Remote command-line client** for talking to a running
  `RemoteControllable` app. Call a function and print its result with
  `python -m mytk --remote "turn_on()"` or the standalone `mytk-remote`
  console script (`mytk-remote "add(2, 3)" --port 9000`). `--list` prints the
  exposed functions and their signatures; `--host`/`--port`/`--app-name`
  select and verify the target. Arguments are parsed as Python literals with
  `ast` (no code execution); a bare name means a no-argument call.

## [1.6.1]
### Added
- **`remote_command`** decorator and
  **`RemoteControllable.register_remote_commands()`** for exposing methods
  declared in a class body. `@app.remote` cannot decorate methods at
  class-definition time (there is no live app yet), so tag them with
  `@remote_command` (bare or `@remote_command(name="...")`) and call
  `app.register_remote_commands()` once to register them all. Purely additive:
  existing `self.remote(...)` / `@app.remote` usage is unchanged.

## [1.4.0] - 2026-06-18
### Added
- **`SVGImage`** — a widget that displays an SVG document, rasterized with the
  [`resvg`](https://pypi.org/project/resvg-py/) engine (full SVG fidelity,
  including text, gradients and clipping) and shown through the existing
  `Image`/`ttk.Label` pipeline. Because the source is vector, it re-renders on
  resize for crisp output. Construct it from a path or string:
  `SVGImage(filepath="drawing.svg")` / `SVGImage(data="<svg ...>")`. Accepts
  dropped `.svg` files via `accept_dropped_svg_files()`.
  - New optional extra `pip install mytk[svg]` (`resvg-py`); also installed on
    demand at first use, like the other extras.
- New example app `mytk.example_apps.svgviewer_app`.

### Fixed
- Drag-and-drop now accepts `file://` URIs (percent-encoded, possibly with a
  trailing newline) delivered by GNOME/GTK file managers, which were previously
  dropped silently. The fix is in the shared `dnd.dropped_paths` parser, so it
  applies to every drop target (`SVGImage`, `View3D`, `TableView`, plots).

## [1.3.0] - 2026-06-13
### Changed
- **Heavy/platform-sensitive features are now optional extras; the default
  install stays cross-platform.** `pip install mytk` still brings the common,
  universally pip-installable modules (matplotlib, numpy, pandas, openpyxl,
  pyperclip, requests, Pillow), but the features that need native libraries,
  hardware or a GL context are opt-in:
  - `pip install mytk[video]`  — OpenCV, for `VideoView`
  - `pip install mytk[view3d]` — trimesh + moderngl, for `View3D`
  - `pip install mytk[dnd]`    — tkdnd, for drag-and-drop
  - `pip install mytk[all]`    — all of the above
  All of these also install on demand at first use (via `ModulesManager`), so
  nothing breaks if you skip the extra.
- Dropped `scipy` and `packaging` as declared dependencies — neither is used by
  the library (`packaging` still arrives transitively via matplotlib).

### Fixed
- `VideoView` no longer imported OpenCV at module load, so `import mytk` no longer
  pulls in `opencv-python` (or numpy through it). All third-party modules are now
  imported lazily — `import mytk` touches only the Python standard library.

## [1.2.2] - 2026-06-13
### Fixed
- `View3D` crashed on every render when shown before any geometry was loaded
  (e.g. `view3d_app` opened without a file): the now-default pyrender backend
  always builds a camera pose from the bounding-box centre, which is unset until
  a mesh loads. The camera now falls back to the origin, so an empty viewer
  renders its background and accepts a dropped/loaded file normally.

### Added
- The capabilities demo's `View3D` now accepts dropped mesh files too (when
  `tkinterdnd2` is already installed).

## [1.2.1] - 2026-06-13
### Fixed
- `View3D` hung the app when placed content-sized (no `sticky`/weight, as in the
  capabilities demo): it blitted frames into a `ttk.Label`, which sized itself to
  each rendered image and re-triggered `<Configure>`, growing the widget on every
  frame in a runaway resize loop. It now renders into a `tk.Canvas`, whose size
  is set by the layout and unaffected by what is drawn, so there is no feedback.

## [1.2.0] - 2026-06-13
### Added
- **Drag-and-drop**: any widget can accept files dropped from the OS file
  manager via `Base.accept_dropped_files(callback)` (new `DragAndDropCapable`
  mixin, modelled on `EventCapable`). Built on the optional `tkinterdnd2`/tkdnd
  extension, installed on demand and matched to the running Tcl version; the
  callback runs on the next event-loop tick (safe for dialogs/slow work), and
  drag-and-drop degrades gracefully when the extension can't be loaded.
- **`View3D`**: an embedded off-screen 3D mesh viewer. Loads GLB/GLTF/OBJ/PLY/STL
  via trimesh and renders it inside a normal myTk layout — drag to orbit, scroll
  to zoom, drop a mesh onto it to load. `View3D(...)` is a factory that picks a
  backend (`View3DPyrender` preferred, `View3DModernGL` fallback); per-vertex
  glTF `COLOR_0` alpha is honoured so translucent meshes render correctly. Heavy
  dependencies are optional and installed on demand.
- New examples: `view3d_app.py` and `dnd_app.py`; the capabilities demo
  (`example.py`) now includes a `View3D`, and `pydatagraph_app.py` loads
  Excel/CSV files by drag-and-drop.

## [1.1.0] - 2026-05-23
### Added
- `grid_into(fill=...)` resize shortcut: sets the child's `sticky` and the parent row/column `weight` together so a widget actually grows with the window. Accepts `True`/`"both"`, `"x"`/`"width"`, `"y"`/`"height"`. Existing explicit (nonzero) weights are preserved; cannot be combined with an explicit `sticky`.

### Changed
- `View` and `Box` now disable grid propagation (`grid_propagate(False)`) when **both** `width` and `height` are given, so the requested pixel size is honored instead of being silently overridden by the size of their children. A single dimension (e.g. `Box(width=100)`) or no dimension still sizes to content as before. `View`'s `width`/`height` are now optional — `View()` produces a content-sized frame.

### Fixed
- `grid_into(describe=True)` diagnostics: width/height were swapped (n/s reported as width, e/w as height) and the "expands to fill extra space" booleans were inverted (printed `True` when weight was 0). Output now reports `(width, height)` correctly.

## [0.10.11] - 2026-02-26
### Fixed
- `TabularData._normalize_record()` no longer mutates `required_fields` on every insert
- `TabularData.record()` and `update_record()` now correctly look up records by UUID objects (not just strings)
- `SimpleDialog` key shortcuts (`<Return>`, `<Escape>`) now assigned after buttons are created, not before
- Several bugs fixed in `entries.py`: `Entry` binding order, `FormattedEntry` display initialisation, `FormattedEntry` crash on non-numeric input, `FormattedEntry.value` setter coercion, `CellEntry` focusout reference, `LabelledEntry` value passthrough
- `NumericEntry` consolidated into `IntEntry`; `NumericEntry` kept as alias for backwards compatibility

### Added
- `formatted_entry_app.py` example demonstrating `FormattedEntry` with various format strings

## [0.10.10] - 2026-02-25
### Changed
- `CanvasView.is_disabled` and `Dialog.is_disabled` now propagate disabled/enabled state to all descendant widgets

## [0.10.9] - 2026-02-25
### Changed
- `View.is_disabled` now recursively propagates the disabled/enabled state to all descendant widgets (same behaviour as `Box`)
- Refactored `_propagate_disabled()` helper from `Box` into `Base` to avoid duplication

## [0.10.8] - 2026-02-25
### Changed
- `Box.is_disabled` now recursively propagates the disabled/enabled state to all descendant widgets; disabling a `Box` grays out all contained controls automatically

## [0.10.7] - 2026-02-25
### Added
- `position` parameter on `App`, `Window`, and `Dialog` for named screen placement: `"center"`, `"top-left"`, `"top-right"`, `"bottom-left"`, `"bottom-right"`
- `EventCapable._bind_destroy_cancel()`: automatically cancels all tracked `after()` tasks when a widget is destroyed; called by `grid_into`/`pack_into`/`place_into` as a safety net; convention is to also call it at the end of `create_widget()` overrides
- `_BaseWidget._bind_destroy_cancel()`: no-op fallback so subclasses can safely call it regardless of MRO
- `App.__init__` binds `<Destroy>` on root to cancel all pending Tcl `after`/`after_idle` events via `after info`

### Fixed
- `apply_window_position` deferred callback no longer causes `invalid command name` errors when the widget is destroyed before the `after_idle` fires

## [0.10.6] - 2026-02-24
### Fixed
- `XYPlot.create_widget` was assigning to `self.first_axis` which is a read-only computed property, causing `AttributeError` via `Bindable.__setattr__`; fix calls `self.figure.add_subplot()` directly (same pattern as `Histogram`)

## [0.10.5] - 2026-02-24
### Fixed
- `Histogram.create_widget` never added a subplot, leaving `first_axis` as `None` and causing a crash in `clear_plot()` / `update_plot()` when the histogram was updated (e.g. in `MicroscopeApp`)

## [0.10.4] - 2026-02-24
### Fixed
- `App(no_window=True)` now actually withdraws the main window — the parameter was previously accepted but silently ignored
- Removed stale `no_window=True` from `envtest.py`; tests need a visible window and the parameter had no effect before this fix

## [0.10.3] - 2026-02-18
### Added
- `progressbar_app.py` example demonstrating three ways to update a `ProgressBar`: direct value assignment, `step()`, and background thread via `schedule_on_main_thread()`

## [0.10.2] - 2026-02-18
### Added
- `bring_to_front=True` option on `App` — uses `osascript` on macOS to reliably activate the process window, overcoming editor focus reclaim

## [0.10.1] - 2026-02-17
### Fixed
- `ProgressBar` and `ProgressWindow` fully implemented and tested
- `ProgressBar.step()` now updates `value_variable` directly (bypasses unreliable `ttk.Progressbar.step()` sync)
- `ProgressWindow` exposes `self.progress_bar` after `run()`
- Notification handlers guard against stale observers with `try/except` around `winfo_exists()`

## [0.9.15] - 2026-02-14
### Added
- `Configurable` mixin and `ConfigModel` class for declarative property management with automatic validation and dialog generation (`ConfigurableNumericProperty`, `ConfigurableStringProperty`, `ConfigurationDialog`)

### Fixed
- Mutation-during-iteration bug in `after_cancel_all()`
- `Entry.__init__` was resetting initial value to empty string
- Wildcard re-export and missing `partial` import
- Hanging test in `testCustomDialogs`
- Dead code, hardcoded path, and optional `cv2` import
- Modernized project structure to current Python packaging standards

## [0.9.12] - 2025-xx-xx
### Added
- `schedule_on_main_thread()` on `App` for safely dispatching work from background threads
- `is_main_thread()` utility function
