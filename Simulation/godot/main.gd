extends Control

const ROUTE_COLORS := [Color("0072b2"), Color("d55e00"), Color("009e73")]
var scenario: Dictionary = {}
var route_progress := 0.0
var paused := true
var playback := 1.0
var status_label: Label

func _ready() -> void:
	var path := ""
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		path = args[0]
	else:
		path = "../../docs/dashboard/examples/kagithane_mecidiyekoy.json"
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		status_label = Label.new()
		status_label.text = "Cannot open scenario JSON: " + path
		add_child(status_label)
		return
	var parsed = JSON.parse_string(file.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("Scenario JSON must contain an object")
		return
	scenario = parsed
	build_hud()
	set_process(true)
	queue_redraw()

func build_hud() -> void:
	var panel := VBoxContainer.new()
	panel.position = Vector2(24, 18)
	panel.add_theme_constant_override("separation", 8)
	add_child(panel)
	var title := Label.new()
	title.text = "Visualisation only — not a driving simulator"
	title.add_theme_font_size_override("font_size", 20)
	panel.add_child(title)
	var badge := Label.new()
	badge.text = "Exploratory — not validated"
	panel.add_child(badge)
	status_label = Label.new()
	panel.add_child(status_label)
	var controls := HBoxContainer.new()
	panel.add_child(controls)
	for label in ["Pause / Play", "Restart", "1x", "5x", "20x", "60x"]:
		var button := Button.new()
		button.text = label
		button.pressed.connect(_on_control.bind(label))
		controls.add_child(button)
	update_status()

func _on_control(label: String) -> void:
	if label == "Pause / Play":
		paused = not paused
	elif label == "Restart":
		route_progress = 0.0
		paused = true
	elif label.ends_with("x"):
		playback = float(label.trim_suffix("x"))
	update_status()

func _process(delta: float) -> void:
	if paused or scenario.is_empty():
		return
	var routes: Array = scenario.get("routes", [])
	var chosen_id: String = scenario.get("selection", {}).get("model_route_id", "")
	var chosen: Dictionary = {}
	for route in routes:
		if route.get("route_id") == chosen_id:
			chosen = route
	var duration := float(chosen.get("duration_min", 1.0)) * 60.0
	route_progress = minf(1.0, route_progress + delta * playback / maxf(duration, 1.0))
	if route_progress >= 1.0:
		paused = true
	update_status()
	queue_redraw()

func update_status() -> void:
	if status_label == null:
		return
	status_label.text = "Scenario %s · path progress %d%% · playback %gx" % [scenario.get("scenario_id", ""), int(route_progress * 100.0), playback]

func _draw() -> void:
	if scenario.is_empty():
		return
	var routes: Array = scenario.get("routes", [])
	var box := Rect2(32, 170, size.x - 64, size.y - 210)
	draw_rect(box, Color("e8eef0"), true)
	var all: Array = []
	for route in routes:
		all.append_array(route.get("geometry", []))
	if all.is_empty():
		return
	var min_lon := INF
	var max_lon := -INF
	var min_lat := INF
	var max_lat := -INF
	for coordinate in all:
		min_lon = minf(min_lon, float(coordinate[0]))
		max_lon = maxf(max_lon, float(coordinate[0]))
		min_lat = minf(min_lat, float(coordinate[1]))
		max_lat = maxf(max_lat, float(coordinate[1]))
	var margin := 26.0
	var to_point := func(c: Array) -> Vector2:
		return Vector2(box.position.x + margin + (float(c[0]) - min_lon) / maxf(max_lon - min_lon, 0.000001) * (box.size.x - margin * 2.0), box.position.y + margin + (max_lat - float(c[1])) / maxf(max_lat - min_lat, 0.000001) * (box.size.y - margin * 2.0))
	for index in routes.size():
		var route: Dictionary = routes[index]
		var points := PackedVector2Array()
		for c in route.get("geometry", []):
			points.append(to_point.call(c))
		if points.size() > 1:
			draw_polyline(points, ROUTE_COLORS[index % ROUTE_COLORS.size()], 4.0 if route.get("selected_by_model", false) else 2.0, true)
	if routes.size() > 0:
		var first_route: Dictionary = routes[0]
		var geometry: Array = first_route.get("geometry", [])
		if geometry.size() > 1:
			draw_circle(to_point.call(geometry[0]), 6.0, Color("10232f"))
			var chosen_route: Dictionary = routes[0]
			for route in routes:
				if route.get("selected_by_model", false):
					chosen_route = route
			var path: Array = chosen_route.get("geometry", [])
			var step_index := int(route_progress * maxf(0, path.size() - 1))
			draw_circle(to_point.call(path[step_index]), 8.0, Color("6b4eff"))
