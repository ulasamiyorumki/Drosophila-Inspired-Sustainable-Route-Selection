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
	var environment_node := get_node_or_null("WorldEnvironment") as WorldEnvironment
	if environment_node == null:
		environment_node = WorldEnvironment.new()
		environment_node.name = "WorldEnvironment"
		add_child(environment_node)
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("315b91")
	sky_material.sky_horizon_color = Color("d4dbe5")
	sky_material.ground_bottom_color = Color("343b49")
	sky_material.ground_horizon_color = Color("aeb6c3")
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("cad7ee")
	environment.ambient_light_energy = 0.72
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_exposure = 1.0
	environment.glow_enabled = true
	environment.glow_intensity = 0.18
	environment.glow_strength = 0.35
	environment.glow_bloom = 0.04
	environment.fog_enabled = true
	environment.fog_light_color = Color("c1cddd")
	environment.fog_light_energy = 0.8
	environment.fog_density = 0.0007
	environment.fog_sky_affect = 0.12
	environment_node.environment = environment
	var sun := get_node_or_null("Sun") as DirectionalLight3D
	if sun == null:
		sun = DirectionalLight3D.new()
		sun.name = "Sun"
		add_child(sun)
	sun.rotation_degrees = Vector3(-48, -26, 0)
	sun.light_color = Color("fff0d7")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 180.0
	sun.directional_shadow_fade_start = 0.82
	sun.shadow_bias = 0.035
	sun.shadow_normal_bias = 1.2
	sun.shadow_blur = 1.0
	sun.light_angular_distance = 0.45
	var floor := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(1200, 1200)
	floor.mesh = floor_mesh
	floor.position = Vector3(scene_center.x, -0.25, scene_center.z)
	floor.material_override = _material(Color("66715f"), 1.0)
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
			asphalt.normal_texture = _make_surface_normal(0.16)
			asphalt.normal_scale = 0.12
			shoulder.cull_mode = BaseMaterial3D.CULL_DISABLED
			asphalt.cull_mode = BaseMaterial3D.CULL_DISABLED
			_add_strip(points, (ROAD_WIDTH_M + 3.0) * WORLD_SCALE, shoulder, 0.005)
			_add_strip(points, ROAD_WIDTH_M * WORLD_SCALE, asphalt, 0.012)
			_add_lane_dashes(points)
			_add_road_edge_lines(points)
			_add_sidewalks(points)
			_add_street_trees(points)
			_add_traffic_lights(points)
		else:
			var alt_material := _material(ROUTE_COLORS[i % ROUTE_COLORS.size()], 0.55, true)
			_add_strip(points, 0.12, alt_material, 0.11)


func _add_strip(points: Array, width: float, material: StandardMaterial3D, height: float) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var edge_pairs := _ribbon_edges(points, width, height)
	if edge_pairs.size() < 2:
		return
	for pair in edge_pairs:
		var distance_ratio := float(pair["distance"]) / maxf(float(pair["total"]), 0.001)
		tool.set_uv(Vector2(0.0, distance_ratio * float(pair["total"]) / maxf(width, 0.001)))
		tool.add_vertex(pair["left"])
		tool.set_uv(Vector2(1.0, distance_ratio * float(pair["total"]) / maxf(width, 0.001)))
		tool.add_vertex(pair["right"])
	for i in range(edge_pairs.size() - 1):
		var a := i * 2
		var b := a + 2
		tool.add_index(a)
		tool.add_index(b)
		tool.add_index(a + 1)
		tool.add_index(b)
		tool.add_index(b + 1)
		tool.add_index(a + 1)
	tool.generate_normals()
	tool.generate_tangents()
	tool.set_material(material)
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = tool.commit()
	mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mesh_instance)


func _ribbon_edges(points: Array, width: float, height: float) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if points.size() < 2:
		return result
	var segment_sides: Array[Vector3] = []
	var cumulative := 0.0
	var distances: Array[float] = [0.0]
	for i in range(points.size() - 1):
		var delta: Vector3 = points[i + 1] - points[i]
		if delta.length_squared() < 0.000001:
			segment_sides.append(Vector3.ZERO)
		else:
			var direction := delta.normalized()
			segment_sides.append(Vector3(-direction.z, 0.0, direction.x))
		cumulative += delta.length()
		distances.append(cumulative)
	for i in points.size():
		var side: Vector3
		if i == 0:
			side = segment_sides[0]
		elif i == points.size() - 1:
			side = segment_sides[-1]
		else:
			var before := segment_sides[i - 1]
			var after := segment_sides[i]
			var miter := (before + after).normalized()
			if miter.length_squared() < 0.001:
				miter = after
			var denominator := maxf(absf(miter.dot(after)), 0.35)
			side = miter * minf(1.0 / denominator, 2.5)
		var offset := side * width * 0.5
		var center: Vector3 = points[i] + Vector3.UP * height
		result.append({
			"left": center + offset,
			"right": center - offset,
			"distance": distances[i],
			"total": cumulative
		})
	return result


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


func _offset_path(points: Array, offset: float) -> Array[Vector3]:
	var result: Array[Vector3] = []
	if points.size() < 2:
		return result
	for i in points.size():
		var direction: Vector3
		if i == 0:
			direction = (points[1] - points[0]).normalized()
		elif i == points.size() - 1:
			direction = (points[i] - points[i - 1]).normalized()
		else:
			direction = (points[i + 1] - points[i - 1]).normalized()
		var side := Vector3(-direction.z, 0.0, direction.x)
		result.append(points[i] + side * offset)
	return result


func _add_road_edge_lines(points: Array) -> void:
	var line_material := _material(Color("d8d8d0"), 0.82, true)
	var edge_offset := (ROAD_WIDTH_M * 0.5 - 0.28) * WORLD_SCALE
	for side in [-1.0, 1.0]:
		var edge_path := _offset_path(points, edge_offset * side)
		_add_strip(edge_path, 0.075 * WORLD_SCALE, line_material, 0.019)


func _add_sidewalks(points: Array) -> void:
	var sidewalk := _material(Color("aaa99f"), 0.96)
	var curb := _material(Color("d0cec4"), 0.9)
	var sidewalk_offset := (ROAD_WIDTH_M * 0.5 + 1.05) * WORLD_SCALE
	for side in [-1.0, 1.0]:
		var path := _offset_path(points, sidewalk_offset * side)
		_add_strip(path, 1.9 * WORLD_SCALE, sidewalk, 0.018)
		var curb_path := _offset_path(points, (ROAD_WIDTH_M * 0.5 + 2.0) * WORLD_SCALE * side)
		_add_strip(curb_path, 0.16 * WORLD_SCALE, curb, 0.026)


func _add_street_trees(points: Array) -> void:
	# Use irregular small groups instead of continuous rows of trees.
	var total := _path_length(points)
	var distance := 18.0 * WORLD_SCALE
	var rng := RandomNumberGenerator.new()
	rng.seed = 240612
	var group_index := 0
	while distance < total - 12.0 * WORLD_SCALE:
		var group_size: int = [3, 5, 1, 4][group_index % 4]
		var side_sign := -1.0 if group_index % 2 == 0 else 1.0
		for tree_index in group_size:
			var tree_distance: float = distance + float(tree_index) * rng.randf_range(4.0, 6.0) * WORLD_SCALE
			if tree_distance >= total - 8.0 * WORLD_SCALE:
				break
			var center := _point_at_distance(points, tree_distance)
			var ahead := _point_at_distance(points, minf(total, tree_distance + 0.25))
			var direction := (ahead - center).normalized()
			var side := Vector3(-direction.z, 0.0, direction.x)
			var tree_pos: Vector3 = center + side * (5.8 * WORLD_SCALE * side_sign)
			_add_road_tree(tree_pos, rng.randf_range(0.82, 1.08))
		distance += (22.0 + rng.randf_range(12.0, 24.0)) * WORLD_SCALE
		group_index += 1


func _add_road_tree(position: Vector3, scale_factor: float) -> void:
	var trunk := MeshInstance3D.new()
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.035 * scale_factor
	trunk_mesh.bottom_radius = 0.05 * scale_factor
	trunk_mesh.height = 0.30 * scale_factor
	trunk.mesh = trunk_mesh
	trunk.position = position + Vector3.UP * trunk_mesh.height * 0.5
	trunk.material_override = _material(Color("79583f"), 0.96)
	add_child(trunk)
	var canopy := MeshInstance3D.new()
	var crown := SphereMesh.new()
	crown.radius = 0.16 * scale_factor
	crown.height = 0.32 * scale_factor
	canopy.mesh = crown
	canopy.position = position + Vector3.UP * (0.34 * scale_factor)
	canopy.material_override = _material(Color("47775a"), 0.94)
	add_child(canopy)


func _add_traffic_lights(points: Array) -> void:
	var total := _path_length(points)
	for fraction in [0.32, 0.68]:
		var distance: float = total * fraction
		var center := _point_at_distance(points, distance)
		var ahead := _point_at_distance(points, minf(total, distance + 0.25))
		var direction := (ahead - center).normalized()
		var side := Vector3(-direction.z, 0.0, direction.x)
		_add_crosswalk(center, direction)
		_add_traffic_light(center + side * (ROAD_WIDTH_M * 0.5 + 2.5) * WORLD_SCALE)


func _add_crosswalk(center: Vector3, direction: Vector3) -> void:
	var stripe_material := _material(Color("e6e5dc"), 0.86, true)
	var side := Vector3(-direction.z, 0.0, direction.x)
	for i in 7:
		var stripe := MeshInstance3D.new()
		var stripe_mesh := BoxMesh.new()
		stripe_mesh.size = Vector3(ROAD_WIDTH_M * 0.72 * WORLD_SCALE, 0.012, 0.22 * WORLD_SCALE)
		stripe.mesh = stripe_mesh
		stripe.position = center + direction * ((float(i) - 3.0) * 0.30 * WORLD_SCALE) + Vector3.UP * 0.026
		stripe.look_at(stripe.position + side, Vector3.UP)
		stripe.material_override = stripe_material
		stripe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(stripe)


func _add_traffic_light(position: Vector3) -> void:
	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.018
	pole_mesh.bottom_radius = 0.025
	pole_mesh.height = 0.36
	pole.mesh = pole_mesh
	pole.position = position + Vector3.UP * 0.18
	pole.material_override = _material(Color("525a60"), 0.9)
	add_child(pole)
	var housing := MeshInstance3D.new()
	var housing_mesh := BoxMesh.new()
	housing_mesh.size = Vector3(0.065, 0.14, 0.05)
	housing.mesh = housing_mesh
	housing.position = position + Vector3(0.0, 0.36, 0.0)
	housing.material_override = _material(Color("242a30"), 0.82)
	add_child(housing)
	for i in 3:
		var lamp := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = 0.014
		sphere.height = 0.028
		lamp.mesh = sphere
		lamp.position = position + Vector3(0.0, 0.405 - i * 0.04, 0.028)
		var colors := [Color("e45a52"), Color("e6bd55"), Color("65bd78")]
		lamp.material_override = _material(colors[i], 0.28, true)
		add_child(lamp)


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
	var vertex_index := 0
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
		vertex_index = _append_road(surface, points, width_m * WORLD_SCALE, 0.004, vertex_index)
		count += 1
	surface.generate_normals()
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = surface.commit()
	var asphalt := _material(Color("555b64"), 0.9)
	asphalt.normal_texture = _make_surface_normal(0.18)
	asphalt.normal_scale = 0.12
	mesh_instance.material_override = asphalt
	mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mesh_instance)
	print("OSM side streets loaded: %d" % count)


func _append_road(
	surface: SurfaceTool, points: Array, width: float, height: float, base_index: int
) -> int:
	var edge_pairs := _ribbon_edges(points, width, height)
	if edge_pairs.size() < 2:
		return base_index
	for pair in edge_pairs:
		surface.set_uv(Vector2(0.0, float(pair["distance"]) / maxf(width, 0.001)))
		surface.add_vertex(pair["left"])
		surface.set_uv(Vector2(1.0, float(pair["distance"]) / maxf(width, 0.001)))
		surface.add_vertex(pair["right"])
	for i in range(edge_pairs.size() - 1):
		var a: int = base_index + i * 2
		var b: int = a + 2
		surface.add_index(a)
		surface.add_index(b)
		surface.add_index(a + 1)
		surface.add_index(b)
		surface.add_index(b + 1)
		surface.add_index(a + 1)
	return base_index + edge_pairs.size() * 2


func _nearest_road_point(point: Vector3, road_segments: Array[Dictionary]) -> Vector3:
	var p := Vector2(point.x, point.z)
	var nearest := Vector2.ZERO
	var best_distance := INF
	for segment in road_segments:
		var a: Vector2 = segment["a"]
		var b: Vector2 = segment["b"]
		var ab := b - a
		var length_squared := ab.length_squared()
		if length_squared < 0.000001:
			continue
		var t := clampf((p - a).dot(ab) / length_squared, 0.0, 1.0)
		var candidate := a + ab * t
		var distance := p.distance_squared_to(candidate)
		if distance < best_distance:
			best_distance = distance
			nearest = candidate
	return Vector3(nearest.x, 0.0, nearest.y)


func _build_osm_buildings() -> void:
	# A lightweight illustrative streetscape placed along the selected route.
	# It intentionally does not attempt to reproduce every OSM building footprint.
	if selected_points.size() < 2:
		return
	var total := _path_length(selected_points)
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261211
	var distance := 24.0 * WORLD_SCALE
	var building_count := 0
	var palette := [
		Color("d8d0c2"), Color("c9c2b5"), Color("b9c7ca"),
		Color("d6c4ad"), Color("aeb9bd"), Color("d9d5ca")
	]
	while distance < total - 20.0 * WORLD_SCALE and building_count < 180:
		var center := _point_at_distance(selected_points, distance)
		var ahead := _point_at_distance(selected_points, minf(total, distance + 0.35))
		var direction := (ahead - center).normalized()
		if direction.length_squared() < 0.001:
			distance += 55.0 * WORLD_SCALE
			continue
		var side := Vector3(-direction.z, 0.0, direction.x)
		for side_sign in [-1.0, 1.0]:
			# Leave room for the road, sidewalk, and a visible setback.
			if rng.randf() < 0.16:
				continue
			var width_m := rng.randf_range(12.0, 22.0)
			var depth_m := rng.randf_range(10.0, 18.0)
			var height_m := rng.randf_range(8.0, 23.0)
			var width := width_m * WORLD_SCALE
			var depth := depth_m * WORLD_SCALE
			var height := height_m * WORLD_SCALE
			var setback_m := ROAD_WIDTH_M * 0.5 + 5.0 + depth_m * 0.5 + rng.randf_range(1.0, 4.0)
			var outward: Vector3 = side * side_sign
			var building_position: Vector3 = center + outward * setback_m * WORLD_SCALE
			_add_city_building(
				building_position, width, depth, height, palette[rng.randi_range(0, palette.size() - 1)],
				direction, -outward
			)
			building_count += 1
			if building_count >= 180:
				break
		# Spaced-out urban frontage: small clusters with gaps, not a wall of buildings.
		distance += rng.randf_range(34.0, 52.0) * WORLD_SCALE
	print("Illustrative roadside buildings created: %d" % building_count)


func _add_city_building(
	position: Vector3, width: float, depth: float, height: float,
	wall_color: Color, road_direction: Vector3, front_direction: Vector3
) -> void:
	var building_root := Node3D.new()
	building_root.position = position
	building_root.rotation.y = atan2(front_direction.x, front_direction.z)
	add_child(building_root)
	var wall_material := _material(wall_color, 0.94)
	var body := MeshInstance3D.new()
	var body_mesh := BoxMesh.new()
	body_mesh.size = Vector3(width, height, depth)
	body.mesh = body_mesh
	body.position.y = height * 0.5
	body.material_override = wall_material
	building_root.add_child(body)
	var roof := MeshInstance3D.new()
	var roof_mesh := BoxMesh.new()
	roof_mesh.size = Vector3(width * 1.04, 0.07, depth * 1.04)
	roof.mesh = roof_mesh
	roof.position.y = height + 0.035
	roof.material_override = _material(Color("555b63"), 0.9)
	building_root.add_child(roof)
	var glass_material := _material(Color("54798b"), 0.22, true)
	var window_mesh := BoxMesh.new()
	window_mesh.size = Vector3(maxf(0.09, width * 0.12), 0.12, 0.018)
	var floors := clampi(int(height / (0.24)), 2, 5)
	var windows_per_floor := clampi(int(width / 0.30), 2, 4)
	for floor_index in floors:
		var y := 0.20 + float(floor_index) * (height - 0.32) / maxf(1.0, float(floors - 1))
		for window_index in windows_per_floor:
			var window := MeshInstance3D.new()
			window.mesh = window_mesh
			var x := (float(window_index) - float(windows_per_floor - 1) * 0.5) * (width / float(windows_per_floor))
			window.position = Vector3(x, y, depth * 0.5 + 0.012)
			window.material_override = glass_material
			building_root.add_child(window)
	var door := MeshInstance3D.new()
	var door_mesh := BoxMesh.new()
	door_mesh.size = Vector3(0.11, 0.20, 0.02)
	door.mesh = door_mesh
	door.position = Vector3(0.0, 0.10, depth * 0.5 + 0.014)
	door.material_override = _material(Color("4a5058"), 0.9)
	building_root.add_child(door)


func _nearest_road_frame(point: Vector3, road_segments: Array[Dictionary]) -> Dictionary:
	var p := Vector2(point.x, point.z)
	var best_point := Vector2.ZERO
	var best_normal := Vector2.RIGHT
	var best_distance := INF
	for segment in road_segments:
		var a: Vector2 = segment["a"]
		var b: Vector2 = segment["b"]
		var ab := b - a
		var length_squared := ab.length_squared()
		if length_squared < 0.000001:
			continue
		var t := clampf((p - a).dot(ab) / length_squared, 0.0, 1.0)
		var candidate := a + ab * t
		var distance := p.distance_squared_to(candidate)
		if distance < best_distance:
			best_distance = distance
			best_point = candidate
			var direction := ab.normalized()
			best_normal = Vector2(-direction.y, direction.x)
	return {
		"point": Vector3(best_point.x, 0.0, best_point.y),
		"normal": Vector3(best_normal.x, 0.0, best_normal.y)
	}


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
	car.scale = Vector3.ONE * (1.25 if with_fly else 1.05)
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
	camera.fov = 48
	camera.far = 12000
	add_child(camera)
	if player_car:
		camera.global_position = _follow_camera_position()
		camera.look_at(_follow_camera_target(), Vector3.UP)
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
		camera.global_position = camera.global_position.lerp(
			_follow_camera_position(), minf(delta * 4.5, 1.0)
		)
		camera.look_at(_follow_camera_target(), Vector3.UP)


func _follow_camera_position() -> Vector3:
	var basis := player_car.global_transform.basis
	return player_car.global_position + basis.z * 8.0 + basis.x * 1.0 + Vector3.UP * 5.8


func _follow_camera_target() -> Vector3:
	var basis := player_car.global_transform.basis
	return player_car.global_position - basis.z * 0.8 + Vector3.UP * 0.55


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


func _make_surface_normal(scale: float) -> Texture2D:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX
	noise.frequency = 0.035
	noise.fractal_octaves = 3
	var texture := NoiseTexture2D.new()
	texture.width = 128
	texture.height = 128
	texture.seamless = true
	texture.as_normal_map = true
	texture.bump_strength = scale
	texture.noise = noise
	return texture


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
