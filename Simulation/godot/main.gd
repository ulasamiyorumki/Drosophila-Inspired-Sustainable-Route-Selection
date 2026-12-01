extends Node3D

## Visualisation only. Route choice and SNN scores are read from the JSON contract.
const ROUTE_COLORS := [Color("56c2f4"), Color("bd9aff"), Color("ffbf66"), Color("72d6c5")]
const WORLD_SCALE := 0.07
const ROAD_WIDTH_M := 7.0
const OSM_PATH := "res://data/atlas_kagithane_osm.json"
const SCENARIO_PATH := "res://data/atlas_kagithane_mecidiyekoy.json"

var scenario: Dictionary = {}
var routes: Array = []
var selected_route: Dictionary = {}
var world_paths: Dictionary = {}
var selected_points: Array[Vector3] = []
var selected_steps: Array = []
var player_car: Node3D
var traffic_cars: Array[Node3D] = []
var camera: Camera3D
var status_label: Label
var speed_label: Label
var clock_label: Label
var step_label: Label
var play_button: Button
var minimap: MiniMap
var playing := false
var follow_camera := true
var playback_factor := 20.0
var simulated_seconds := 0.0
var real_start_msec := 0
var scene_center := Vector3.ZERO
var map_origin_lon := 0.0
var map_origin_lat := 0.0
var map_cos_lat := 1.0
var osm_data: Dictionary = {}


class MiniMap:
	extends Control
	var route_rows: Array = []
	var chosen_route_id := ""

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("101629"), true)
		if route_rows.is_empty():
			return
		var coords: Array = []
		for row in route_rows:
			coords.append_array(row.get("geometry", []))
		if coords.is_empty():
			return
		var min_lon := INF
		var max_lon := -INF
		var min_lat := INF
		var max_lat := -INF
		for c in coords:
			min_lon = minf(min_lon, float(c[0]))
			max_lon = maxf(max_lon, float(c[0]))
			min_lat = minf(min_lat, float(c[1]))
			max_lat = maxf(max_lat, float(c[1]))
		var mean_lat := deg_to_rad((min_lat + max_lat) * 0.5)
		var w := maxf((max_lon - min_lon) * cos(mean_lat), 0.000001)
		var h := maxf(max_lat - min_lat, 0.000001)
		var scale := minf((size.x - 20.0) / w, (size.y - 20.0) / h)
		var origin := Vector2((size.x - w * scale) * 0.5, (size.y - h * scale) * 0.5)
		for i in route_rows.size():
			var route: Dictionary = route_rows[i]
			var path := PackedVector2Array()
			for c in route.get("geometry", []):
				path.append(
					(
						origin
						+ Vector2(
							(float(c[0]) - min_lon) * cos(mean_lat) * scale,
							(max_lat - float(c[1])) * scale
						)
					)
				)
			if path.size() > 1:
				draw_polyline(
					path,
					[Color("56c2f4"), Color("bd9aff"), Color("ffbf66"), Color("72d6c5")][i % 4],
					3.5 if route.get("route_id", "") == chosen_route_id else 1.8,
					true
				)


func _ready() -> void:
	real_start_msec = Time.get_ticks_msec()
	if not _load_scenario():
		get_tree().quit(1)
		return
	if OS.get_cmdline_user_args().has("--smoke-test"):
		_run_smoke_test()
		return
	_build_world()
	_build_osm_roads()
	_build_route_surfaces()
	_build_osm_buildings()
	_build_campus_and_landmarks()
	_build_vehicles()
	_build_camera()
	_build_hud()
	set_process(true)


func _load_scenario() -> bool:
	var args := OS.get_cmdline_user_args()
	var path := ""
	for value in args:
		if value != "--smoke-test":
			path = value
			break
	var file: FileAccess
	if path.is_empty():
		file = FileAccess.open(SCENARIO_PATH, FileAccess.READ)
	else:
		file = FileAccess.open(path, FileAccess.READ)
	if file == null:
		push_error("Scenario JSON could not be opened: " + path)
		return false
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("Scenario JSON must contain a JSON object")
		return false
	scenario = parsed
	routes = scenario.get("routes", [])
	if routes.is_empty():
		push_error("Scenario has no route geometries")
		return false
	var selected_id: String = scenario.get("selection", {}).get("model_route_id", "")
	for route in routes:
		if route.get("route_id", "") == selected_id:
			selected_route = route
	if selected_route.is_empty():
		selected_route = routes[0]
	selected_steps = selected_route.get("steps", [])
	var all_coords: Array = []
	for route in routes:
		var coords: Array = route.get("geometry", [])
		all_coords.append_array(coords)
	# Reproject after the shared origin is known, so every route aligns in the city.
	map_origin_lat = 0.0
	map_origin_lon = 0.0
	for c in all_coords:
		map_origin_lon += float(c[0])
		map_origin_lat += float(c[1])
	map_origin_lon /= maxf(1.0, float(all_coords.size()))
	map_origin_lat /= maxf(1.0, float(all_coords.size()))
	map_cos_lat = cos(deg_to_rad(map_origin_lat))
	for route in routes:
		var path_points: Array[Vector3] = []
		for c in route.get("geometry", []):
			path_points.append(
				Vector3(
					(float(c[0]) - map_origin_lon) * 111320.0 * map_cos_lat * WORLD_SCALE,
					0.0,
					-(float(c[1]) - map_origin_lat) * 110540.0 * WORLD_SCALE
				)
			)
		world_paths[route.get("route_id", "")] = path_points
	var selected_path: Array = world_paths.get(selected_route.get("route_id", ""), [])
	selected_points.assign(selected_path)
	if selected_points.size() < 2:
		push_error("Selected route needs at least two geometry coordinates")
		return false
	var average := Vector3.ZERO
	for point in selected_points:
		average += point
	scene_center = average / selected_points.size()
	return true


func _build_world() -> void:
	var environment_node := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("17213c")
	sky_material.sky_horizon_color = Color("a9c5dc")
	sky_material.ground_bottom_color = Color("18202b")
	sky_material.ground_horizon_color = Color("8993a2")
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("b9c4e0")
	environment.ambient_light_energy = 0.65
	environment_node.environment = environment
	add_child(environment_node)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -26, 0)
	sun.light_color = Color("ffe4c2")
	sun.light_energy = 1.15
	add_child(sun)
	var floor := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(10000, 10000)
	floor.mesh = floor_mesh
	floor.position = Vector3(scene_center.x, -0.25, scene_center.z)
	floor.material_override = _material(Color("50624f"), 1.0)
	add_child(floor)


func _build_route_surfaces() -> void:
	for i in routes.size():
		var route: Dictionary = routes[i]
		var points: Array = world_paths.get(route.get("route_id", ""), [])
		if points.size() < 2:
			continue
		var chosen: bool = route.get("route_id", "") == selected_route.get("route_id", "")
		if chosen:
			var shoulder := _material(Color("a2a5ae"), 0.92)
			var asphalt := _material(Color("414955"), 0.96)
			shoulder.cull_mode = BaseMaterial3D.CULL_DISABLED
			asphalt.cull_mode = BaseMaterial3D.CULL_DISABLED
			_add_strip(points, (ROAD_WIDTH_M + 3.0) * WORLD_SCALE, shoulder, 0.005)
			_add_strip(points, ROAD_WIDTH_M * WORLD_SCALE, asphalt, 0.012)
			_add_lane_dashes(points)
		else:
			var alt_material := _material(ROUTE_COLORS[i % ROUTE_COLORS.size()], 0.55, true)
			_add_strip(points, 0.12, alt_material, 0.11)


func _add_strip(points: Array, width: float, material: StandardMaterial3D, height: float) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(points.size() - 1):
		var a: Vector3 = points[i] + Vector3.UP * height
		var b: Vector3 = points[i + 1] + Vector3.UP * height
		var direction := (b - a).normalized()
		var side := Vector3(-direction.z, 0.0, direction.x) * width * 0.5
		tool.add_vertex(a + side)
		tool.add_vertex(b + side)
		tool.add_vertex(a - side)
		tool.add_vertex(b + side)
		tool.add_vertex(b - side)
		tool.add_vertex(a - side)
	tool.generate_normals()
	tool.set_material(material)
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = tool.commit()
	mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mesh_instance)


func _add_lane_dashes(points: Array) -> void:
	var total := _path_length(points)
	var dash_material := _material(Color("f2e6aa"), 0.8, true)
	var distance := 0.0
	while distance < total:
		var a := _point_at_distance(points, distance)
		var b := _point_at_distance(points, minf(total, distance + 0.52))
		var dash := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.035, 0.018, maxf(0.08, a.distance_to(b)))
		dash.mesh = box
		dash.material_override = dash_material
		dash.position = (a + b) * 0.5 + Vector3.UP * 0.04
		add_child(dash)
		if b.distance_to(a) > 0.001:
			dash.look_at(dash.position + (b - a), Vector3.UP)
		distance += 1.35


func _geo_point(coordinate: Array) -> Vector3:
	return Vector3(
		(float(coordinate[0]) - map_origin_lon) * 111320.0 * map_cos_lat * WORLD_SCALE,
		0.0,
		-(float(coordinate[1]) - map_origin_lat) * 110540.0 * WORLD_SCALE
	)


func _build_osm_roads() -> void:
	var file := FileAccess.open(OSM_PATH, FileAccess.READ)
	if file == null:
		push_warning("OSM street data unavailable: " + OSM_PATH)
		return
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	osm_data = parsed
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 0
	for road in osm_data.get("roads", []):
		var coords: Array = road.get("geometry", [])
		if coords.size() < 2:
			continue
		var points: Array[Vector3] = []
		for coord in coords:
			points.append(_geo_point(coord))
		var kind: String = road.get("highway", "residential")
		var lanes := int(str(road.get("lanes", "2")))
		var width_m := 3.2 if kind == "service" else clampf(float(lanes) * 3.0, 4.5, 12.0)
		_append_road(surface, points, width_m * WORLD_SCALE, 0.004)
		count += 1
	surface.generate_normals()
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = surface.commit()
	mesh_instance.material_override = _material(Color("555b64"), 0.96)
	mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mesh_instance)
	print("OSM side streets loaded: %d" % count)


func _append_road(surface: SurfaceTool, points: Array, width: float, height: float) -> void:
	for i in range(points.size() - 1):
		var a: Vector3 = points[i] + Vector3.UP * height
		var b: Vector3 = points[i + 1] + Vector3.UP * height
		var direction := (b - a).normalized()
		if direction.length_squared() < 0.0001:
			continue
		var side := Vector3(-direction.z, 0.0, direction.x) * width * 0.5
		surface.add_vertex(a + side)
		surface.add_vertex(b + side)
		surface.add_vertex(a - side)
		surface.add_vertex(b + side)
		surface.add_vertex(b - side)
		surface.add_vertex(a - side)


func _build_osm_buildings() -> void:
	if osm_data.is_empty():
		return
	var rows: Array = osm_data.get("buildings", [])
	var mesh := BoxMesh.new()
	mesh.size = Vector3.ONE
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = true
	multi.mesh = mesh
	multi.instance_count = rows.size()
	var palette := [Color("c9bca9"), Color("a9b7c4"), Color("d5cbb8"), Color("9ba6ab"), Color("d6d0c2")]
	for i in rows.size():
		var row: Dictionary = rows[i]
		var coords: Array = row.get("geometry", [])
		if coords.size() < 3:
			multi.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ZERO), Vector3.ZERO))
			continue
		var min_lon := INF; var max_lon := -INF; var min_lat := INF; var max_lat := -INF
		for c in coords:
			min_lon = minf(min_lon, float(c[0])); max_lon = maxf(max_lon, float(c[0]))
			min_lat = minf(min_lat, float(c[1])); max_lat = maxf(max_lat, float(c[1]))
		var center := _geo_point([(min_lon + max_lon) * 0.5, (min_lat + max_lat) * 0.5])
		var width := clampf((max_lon - min_lon) * 111320.0 * map_cos_lat * WORLD_SCALE, 0.35, 8.0)
		var depth := clampf((max_lat - min_lat) * 110540.0 * WORLD_SCALE, 0.35, 8.0)
		var levels := float(str(row.get("levels", ""))) if str(row.get("levels", "")).is_valid_float() else 0.0
		var tagged_height := float(str(row.get("height", ""))) if str(row.get("height", "")).is_valid_float() else 0.0
		var height_m := tagged_height if tagged_height > 0.0 else (levels * 3.0 if levels > 0.0 else 6.0)
		var height := clampf(height_m * WORLD_SCALE, 0.7, 8.0)
		var transform := Transform3D(Basis().scaled(Vector3(width, height, depth)), center + Vector3.UP * height * 0.5)
		multi.set_instance_transform(i, transform)
		multi.set_instance_color(i, palette[i % palette.size()])
	var building_node := MultiMeshInstance3D.new()
	building_node.multimesh = multi
	var material := _material(Color.WHITE, 0.88)
	material.vertex_color_use_as_albedo = true
	building_node.material_override = material
	building_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(building_node)


func _build_campus_and_landmarks() -> void:
	if osm_data.is_empty():
		return
	var amenities: Array = osm_data.get("amenities", [])
	var atlas: Dictionary = {}
	var candidates: Array = []
	for item in amenities:
		var name_text: String = item.get("name", "")
		if name_text.to_lower().contains("atlas") and name_text.to_lower().contains("üniversite"):
			atlas = item
		else:
			candidates.append(item)
	if not atlas.is_empty():
		_add_atlas_campus(_geo_point(atlas.get("coordinates", [])))
	var labelled := 0
	for item in candidates:
		if labelled >= 36:
			break
		var name_text: String = item.get("name", "")
		if name_text.is_empty():
			continue
		var kind: String = item.get("amenity", "")
		if kind not in ["school", "university", "hospital", "clinic", "doctors"]:
			continue
		var pos := _geo_point(item.get("coordinates", []))
		var marker := MeshInstance3D.new()
		var pin := SphereMesh.new(); pin.radius = 0.20; pin.height = 0.4
		marker.mesh = pin
		marker.position = pos + Vector3.UP * 0.22
		marker.material_override = _material(Color("56d7c8") if kind in ["hospital", "clinic", "doctors"] else Color("f4c36a"), 0.35, true)
		add_child(marker)
		var label := Label3D.new()
		label.text = name_text
		label.font_size = 24
		label.pixel_size = 0.012
		label.modulate = Color("f5f4ed")
		label.outline_size = 5
		label.outline_modulate = Color("17202b")
		label.position = pos + Vector3.UP * 0.75
		add_child(label)
		labelled += 1


func _add_atlas_campus(origin: Vector3) -> void:
	var scale := WORLD_SCALE
	var glass := _material(Color("4186a6"), 0.22, false, 0.12)
	var bright_glass := _material(Color("65a9bd"), 0.20, false, 0.18)
	var concrete := _material(Color("d5d8d4"), 0.78)
	var dark_glass := _material(Color("24445a"), 0.20, false, 0.12)
	_add_box(origin, Vector3(60, 4, 34) * scale, concrete)
	_add_box(origin + Vector3(-14, 3, 0) * scale, Vector3(22, 22, 24) * scale, glass)
	_add_box(origin + Vector3(10, 2, -2) * scale, Vector3(30, 16, 24) * scale, bright_glass)
	_add_box(origin + Vector3(0, 1, 14) * scale, Vector3(50, 10, 7) * scale, dark_glass)
	_add_box(origin + Vector3(-5, 25, -1) * scale, Vector3(50, 1, 26) * scale, concrete)
	var sign := Label3D.new()
	sign.text = "T.C. ISTANBUL ATLAS UNIVERSITESI"
	sign.font_size = 32
	sign.pixel_size = 0.008
	sign.modulate = Color("f4f7ff")
	sign.position = origin + Vector3(0, 9, 17.8) * scale
	sign.rotation_degrees = Vector3(0, 180, 0)
	sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sign.outline_size = 6
	sign.outline_modulate = Color("173246")
	add_child(sign)
	for i in 8:
		_add_tree(origin + Vector3(-25 + i * 7, 0, 25) * scale, 0.85)


func _add_box(position: Vector3, dimensions: Vector3, material: StandardMaterial3D) -> void:
	var node := MeshInstance3D.new()
	var box := BoxMesh.new(); box.size = dimensions
	node.mesh = box
	node.position = position + Vector3.UP * dimensions.y * 0.5
	node.material_override = material
	add_child(node)


func _add_tree(position: Vector3, scale_factor: float) -> void:
	var trunk := MeshInstance3D.new()
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.055 * scale_factor
	trunk_mesh.bottom_radius = 0.09 * scale_factor
	trunk_mesh.height = 0.85 * scale_factor
	trunk.mesh = trunk_mesh
	trunk.position = position + Vector3.UP * trunk_mesh.height * 0.5
	trunk.material_override = _material(Color("76533d"), 0.95)
	add_child(trunk)
	var canopy := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.43 * scale_factor
	sphere.height = 0.86 * scale_factor
	canopy.mesh = sphere
	canopy.position = position + Vector3.UP * 0.95 * scale_factor
	canopy.material_override = _material(Color("547a67"), 0.92)
	add_child(canopy)


func _add_building(
	position: Vector3, width: float, depth: float, height: float, rng: RandomNumberGenerator
) -> void:
	var building := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(width, height, depth)
	building.mesh = box
	building.position = position + Vector3.UP * height * 0.5
	var shades := [
		Color("8c94a8"), Color("b48469"), Color("d0b78e"), Color("75879a"), Color("a4a4a0")
	]
	building.material_override = _material(shades[rng.randi_range(0, shades.size() - 1)], 0.94)
	add_child(building)
	var roof := MeshInstance3D.new()
	var roof_box := BoxMesh.new()
	roof_box.size = Vector3(width * 1.04, 0.08, depth * 1.04)
	roof.mesh = roof_box
	roof.position = position + Vector3.UP * (height + 0.04)
	roof.material_override = _material(Color("45495c"), 0.9)
	add_child(roof)


func _build_vehicles() -> void:
	player_car = _make_car(Color("bd6454"), true)
	add_child(player_car)
	var total := _path_length(selected_points)
	var traffic_colors := [Color("6d8da9"), Color("c8a77a"), Color("7b9b79"), Color("d4d0c4"), Color("aa7b8c"), Color("7485ad"), Color("c58f54"), Color("8aa8a8")]
	for i in 8:
		var traffic := _make_car(traffic_colors[i], false)
		add_child(traffic)
		traffic_cars.append(traffic)
		var distance := total * (0.10 + 0.105 * i)
		var point := _point_at_distance(selected_points, distance)
		var ahead := _point_at_distance(selected_points, minf(total, distance + 0.15))
		_place_vehicle(traffic, point + Vector3((float(i) - 0.5) * 0.2, 0, 0), ahead - point)
	_update_vehicle_positions()


func _make_car(body_color: Color, with_fly: bool) -> Node3D:
	var car := Node3D.new()
	var paint := _material(body_color, 0.34, false, 0.22)
	var dark := _material(Color("252a35"), 0.55)
	var glass := _material(Color("82b4ca"), 0.18, false, 0.16)
	var body := MeshInstance3D.new()
	var body_mesh := BoxMesh.new()
	body_mesh.size = Vector3(0.38, 0.18, 0.74)
	body.mesh = body_mesh
	body.position = Vector3(0, 0.26, 0)
	body.material_override = paint
	car.add_child(body)
	var hood := MeshInstance3D.new()
	var hood_mesh := BoxMesh.new()
	hood_mesh.size = Vector3(0.36, 0.11, 0.24)
	hood.mesh = hood_mesh
	hood.position = Vector3(0, 0.31, -0.23)
	hood.material_override = paint
	car.add_child(hood)
	var cabin := MeshInstance3D.new()
	var cabin_mesh := BoxMesh.new()
	cabin_mesh.size = Vector3(0.28, 0.19, 0.31)
	cabin.mesh = cabin_mesh
	cabin.position = Vector3(0, 0.42, 0.045)
	cabin.material_override = glass
	car.add_child(cabin)
	for x in [-0.205, 0.205]:
		for z in [-0.22, 0.22]:
			var wheel := MeshInstance3D.new()
			var wheel_mesh := CylinderMesh.new()
			wheel_mesh.top_radius = 0.09
			wheel_mesh.bottom_radius = 0.09
			wheel_mesh.height = 0.055
			wheel.mesh = wheel_mesh
			wheel.rotation_degrees.z = 90
			wheel.position = Vector3(x, 0.15, z)
			wheel.material_override = dark
			car.add_child(wheel)
	if with_fly:
		_add_fly_pilot(car)
	# Keep the vehicle close to a plausible road scale after route coordinates
	# are converted from metres into the scene's visual units.
	car.scale = Vector3.ONE * 1.05
	return car


func _add_fly_pilot(car: Node3D) -> void:
	var dark_body := _material(Color("5b3e39"), 0.5)
	var amber := _material(Color("9a6844"), 0.45)
	var red_eye := _material(Color("c34f4d"), 0.25, false, 0.4)
	var wing_mat := _material(Color("b8d9e6"), 0.25, false, 0.28)
	var abdomen := MeshInstance3D.new()
	var abdomen_mesh := SphereMesh.new()
	abdomen_mesh.radius = 0.105
	abdomen_mesh.height = 0.29
	abdomen.mesh = abdomen_mesh
	abdomen.position = Vector3(0, 0.48, 0.11)
	abdomen.material_override = dark_body
	car.add_child(abdomen)
	var head := MeshInstance3D.new()
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.12
	head_mesh.height = 0.24
	head.mesh = head_mesh
	head.position = Vector3(0, 0.58, -0.045)
	head.material_override = amber
	car.add_child(head)
	for x in [-0.085, 0.085]:
		var eye := MeshInstance3D.new()
		var eye_mesh := SphereMesh.new()
		eye_mesh.radius = 0.064
		eye_mesh.height = 0.128
		eye.mesh = eye_mesh
		eye.position = Vector3(x, 0.6, -0.118)
		eye.material_override = red_eye
		car.add_child(eye)
	for side in [-1.0, 1.0]:
		var wing := MeshInstance3D.new()
		var wing_mesh := SphereMesh.new()
		wing_mesh.radius = 0.11
		wing_mesh.height = 0.035
		wing.mesh = wing_mesh
		wing.scale = Vector3(1.0, 1.0, 1.75)
		wing.position = Vector3(side * 0.15, 0.54, 0.12)
		wing.rotation_degrees.y = side * -20
		wing.material_override = wing_mat
		car.add_child(wing)


func _build_camera() -> void:
	camera = Camera3D.new()
	camera.current = true
	camera.fov = 54
	camera.far = 12000
	add_child(camera)
	if player_car:
		camera.global_position = (
			player_car.global_position
			+ player_car.global_transform.basis.z * 18.0
			+ Vector3.UP * 9.0
		)
		camera.look_at(player_car.global_position + Vector3(0, 0.45, 0), Vector3.UP)
	else:
		_set_overview_camera()


func _set_overview_camera() -> void:
	var bounds := AABB(selected_points[0], Vector3.ZERO)
	for point in selected_points:
		bounds = bounds.expand(point)
	var span := maxf(bounds.size.x, bounds.size.z)
	var distance := maxf(20.0, span * 0.85)
	camera.global_position = scene_center + Vector3(0, distance * 0.7, distance)
	camera.look_at(scene_center, Vector3.UP)


func _build_hud() -> void:
	var canvas := CanvasLayer.new()
	add_child(canvas)
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	canvas.add_child(root)
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 20)
	margin.add_theme_constant_override("margin_top", 18)
	margin.add_theme_constant_override("margin_right", 20)
	margin.add_theme_constant_override("margin_bottom", 16)
	root.add_child(margin)
	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 0)
	margin.add_child(layout)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 14)
	layout.add_child(header)
	var title_box := _glass_panel()
	header.add_child(title_box)
	var title := Label.new()
	title.text = "Drosophila-Inspired Route Selection"
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", Color("f0edff"))
	title_box.add_child(title)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(spacer)
	var badge_panel := _glass_panel()
	header.add_child(badge_panel)
	var badge := Label.new()
	badge.text = "Exploratory — not validated"
	badge.add_theme_color_override("font_color", Color("f2dcff"))
	badge_panel.add_child(badge)
	var subhead := Label.new()
	subhead.text = (
		"Scenario: %s    ·    Visualisation only — not a driving simulator    ·    Representative traffic, not live    ·    © OpenStreetMap contributors"
		% scenario.get("scenario_id", "")
	)
	subhead.add_theme_font_size_override("font_size", 12)
	subhead.add_theme_color_override("font_color", Color("d3d4e5"))
	subhead.add_theme_constant_override("margin_left", 8)
	subhead.add_theme_constant_override("margin_top", 9)
	layout.add_child(subhead)
	var flexible := Control.new()
	flexible.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout.add_child(flexible)
	var bottom := HBoxContainer.new()
	bottom.add_theme_constant_override("separation", 16)
	layout.add_child(bottom)
	var control_panel := _glass_panel()
	control_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bottom.add_child(control_panel)
	var control_content := VBoxContainer.new()
	control_content.add_theme_constant_override("separation", 5)
	control_panel.add_child(control_content)
	var controls := HBoxContainer.new()
	controls.add_theme_constant_override("separation", 8)
	control_content.add_child(controls)
	play_button = _make_button("Play")
	play_button.pressed.connect(_toggle_play)
	controls.add_child(play_button)
	var restart := _make_button("Restart")
	restart.pressed.connect(_restart)
	controls.add_child(restart)
	for factor in [1.0, 5.0, 20.0, 60.0]:
		var speed_button := _make_button("%.0fx" % factor)
		speed_button.pressed.connect(_set_speed.bind(factor))
		controls.add_child(speed_button)
	var camera_button := _make_button("Follow / Overview")
	camera_button.pressed.connect(_toggle_camera)
	controls.add_child(camera_button)
	status_label = Label.new()
	status_label.add_theme_color_override("font_color", Color("e9e8f4"))
	status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	controls.add_child(status_label)
	var metrics := VBoxContainer.new()
	metrics.add_theme_constant_override("separation", 4)
	control_content.add_child(metrics)
	step_label = Label.new()
	metrics.add_child(step_label)
	speed_label = Label.new()
	metrics.add_child(speed_label)
	clock_label = Label.new()
	metrics.add_child(clock_label)
	var map_panel := _glass_panel()
	map_panel.custom_minimum_size = Vector2(200, 138)
	bottom.add_child(map_panel)
	minimap = MiniMap.new()
	minimap.custom_minimum_size = Vector2(190, 126)
	minimap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	minimap.route_rows = routes
	minimap.chosen_route_id = selected_route.get("route_id", "")
	map_panel.add_child(minimap)
	_update_hud(0, 0.0)


func _glass_panel() -> PanelContainer:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.055, 0.07, 0.12, 0.88)
	style.border_color = Color("7065a7")
	style.set_border_width_all(1)
	style.set_corner_radius_all(12)
	style.content_margin_left = 12
	style.content_margin_right = 12
	style.content_margin_top = 9
	style.content_margin_bottom = 9
	panel.add_theme_stylebox_override("panel", style)
	return panel


func _make_button(text_value: String) -> Button:
	var button := Button.new()
	button.text = text_value
	button.add_theme_font_size_override("font_size", 12)
	return button


func _toggle_play() -> void:
	playing = not playing
	if play_button:
		play_button.text = "Pause" if playing else "Play"


func _restart() -> void:
	simulated_seconds = 0.0
	playing = false
	if play_button:
		play_button.text = "Play"
	_update_vehicle_positions()


func _set_speed(factor: float) -> void:
	playback_factor = factor


func _toggle_camera() -> void:
	follow_camera = not follow_camera
	if not follow_camera:
		_set_overview_camera()


func _process(delta: float) -> void:
	if playing:
		simulated_seconds += delta * playback_factor
		_update_vehicle_positions()
		if _total_duration() > 0 and simulated_seconds >= _total_duration():
			simulated_seconds = _total_duration()
			playing = false
			if play_button:
				play_button.text = "Play"
	_update_hud_for_current_time()
	if follow_camera and player_car:
		var target := (
			player_car.global_position
			+ player_car.global_transform.basis.z * 18.0
			+ Vector3.UP * 9.0
		)
		camera.global_position = camera.global_position.lerp(target, minf(delta * 2.0, 1.0))
		camera.look_at(player_car.global_position + Vector3(0, 0.4, 0), Vector3.UP)


func _update_vehicle_positions() -> void:
	var current_speed := 0.0
	var current_step := 0
	var player_time := minf(simulated_seconds, _total_duration())
	var state := _position_for_time(player_time)
	current_speed = state.speed
	current_step = state.step
	_place_vehicle(player_car, state.position, state.direction)
	for i in traffic_cars.size():
		var offset := _total_duration() * (0.025 + i * 0.085)
		var traffic_state := _position_for_time(
			fmod(simulated_seconds * 0.72 + offset, maxf(_total_duration(), 0.001))
		)
		_place_vehicle(
			traffic_cars[i], traffic_state.position + Vector3(0.12, 0, 0), traffic_state.direction
		)
	_update_hud(current_step, current_speed)


func _position_for_time(seconds: float) -> Dictionary:
	var elapsed := 0.0
	for i in selected_steps.size():
		var step: Dictionary = selected_steps[i]
		var duration := maxf(float(step.get("duration_min", 0.0)) * 60.0, 0.05)
		if seconds <= elapsed + duration or i == selected_steps.size() - 1:
			var fraction := clampf((seconds - elapsed) / duration, 0.0, 1.0)
			var way: Array = step.get("way_points", [0, selected_points.size() - 1])
			var start_index := clampi(int(way[0]), 0, selected_points.size() - 1)
			var end_index := clampi(int(way[1]), start_index, selected_points.size() - 1)
			var position := _interpolate_geometry(start_index, end_index, fraction)
			var direction := (
				_interpolate_geometry(start_index, end_index, minf(1.0, fraction + 0.02)) - position
			)
			return {
				"position": position,
				"direction": direction,
				"speed": float(step.get("mean_speed_kmh", 0.0)),
				"step": i
			}
		elapsed += duration
	return {
		"position": selected_points[-1],
		"direction": selected_points[-1] - selected_points[-2],
		"speed": 0.0,
		"step": max(0, selected_steps.size() - 1)
	}


func _interpolate_geometry(start_index: int, end_index: int, fraction: float) -> Vector3:
	if start_index >= end_index:
		return selected_points[start_index]
	var length := 0.0
	for i in range(start_index, end_index):
		length += selected_points[i].distance_to(selected_points[i + 1])
	var target := length * fraction
	for i in range(start_index, end_index):
		var segment := selected_points[i].distance_to(selected_points[i + 1])
		if target <= segment or i == end_index - 1:
			return selected_points[i].lerp(
				selected_points[i + 1], clampf(target / maxf(segment, 0.0001), 0.0, 1.0)
			)
		target -= segment
	return selected_points[end_index]


func _place_vehicle(vehicle: Node3D, position: Vector3, direction: Vector3) -> void:
	if vehicle == null:
		return
	vehicle.global_position = position + Vector3.UP * 0.04
	if direction.length_squared() > 0.0001:
		vehicle.look_at(vehicle.global_position + direction, Vector3.UP)


func _update_hud_for_current_time() -> void:
	var state := _position_for_time(minf(simulated_seconds, _total_duration()))
	_update_hud(state.step, state.speed)


func _update_hud(step_index: int, speed: float) -> void:
	if status_label == null:
		return
	status_label.text = "%s · %sx" % ["Playing" if playing else "Paused", str(playback_factor)]
	step_label.text = (
		"Step %d / %d"
		% [min(step_index + 1, max(1, selected_steps.size())), max(1, selected_steps.size())]
	)
	speed_label.text = "Step-derived speed: %.1f km/h" % speed
	clock_label.text = (
		"Sim %s · Real %s"
		% [
			_format_time(simulated_seconds),
			_format_time(float(Time.get_ticks_msec() - real_start_msec) / 1000.0)
		]
	)


func _format_time(seconds: float) -> String:
	var total := int(maxf(seconds, 0.0))
	return "%02d:%02d" % [int(total / 60), total % 60]


func _total_duration() -> float:
	var total := 0.0
	for step in selected_steps:
		total += maxf(float(step.get("duration_min", 0.0)) * 60.0, 0.05)
	return total


func _path_length(points: Array) -> float:
	var total := 0.0
	for i in range(points.size() - 1):
		total += points[i].distance_to(points[i + 1])
	return total


func _point_at_distance(points: Array, distance: float) -> Vector3:
	var remaining := distance
	for i in range(points.size() - 1):
		var segment: float = points[i].distance_to(points[i + 1])
		if remaining <= segment or i == points.size() - 2:
			return points[i].lerp(
				points[i + 1], clampf(remaining / maxf(segment, 0.0001), 0.0, 1.0)
			)
		remaining -= segment
	return points[-1]


func _material(
	color: Color, roughness: float, glow := false, metallic := 0.0
) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = roughness
	mat.metallic = metallic
	if glow:
		mat.emission_enabled = true
		mat.emission = color * 0.45
	return mat


func _run_smoke_test() -> void:
	var step_distance := 0.0
	for step in selected_steps:
		step_distance += float(step.get("distance_km", 0.0))
	var route_distance := float(selected_route.get("distance_km", 0.0))
	var relative_error := absf(step_distance - route_distance) / maxf(route_distance, 0.0001)
	var last_state: Dictionary = _position_for_time(_total_duration())
	var reached_end: bool = (
		last_state.position.distance_to(selected_points[-1]) <= WORLD_SCALE * 100.0
	)
	if relative_error > 0.05 or not reached_end:
		push_error(
			(
				"SMOKE FAIL step_distance_km=%.3f route_distance_km=%.3f relative_error=%.3f reached_end=%s"
				% [step_distance, route_distance, relative_error, reached_end]
			)
		)
		get_tree().quit(1)
		return
	print(
		(
			"SMOKE PASS step_distance_km=%.3f route_distance_km=%.3f tolerance=5%% reached_final_waypoint=%s"
			% [step_distance, route_distance, reached_end]
		)
	)
	get_tree().quit(0)
