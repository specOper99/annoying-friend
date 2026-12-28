class_name Mk
extends RefCounted
## Small helpers for building chunky low-poly props in code.

static var _materials: Dictionary = {}


static func mat(color: Color, glow := 0.0) -> StandardMaterial3D:
	var key := "%s/%s" % [color.to_html(), glow]
	if not _materials.has(key):
		_materials[key] = fresh_mat(color, glow)
	return _materials[key]


## A material nobody else shares, for things that change colour.
static func fresh_mat(color: Color, glow := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.85
	if color.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if glow > 0.0:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = glow
	return m


static func shiny(color: Color) -> StandardMaterial3D:
	var m := fresh_mat(color)
	m.roughness = 0.15
	return m


## The same shiny material for everything of one colour.
static func glossy(color: Color) -> StandardMaterial3D:
	var key := "glossy" + color.to_html()
	if not _materials.has(key):
		_materials[key] = shiny(color)
	return _materials[key]


static func add(parent: Node3D, mesh: Mesh, at: Vector3, material: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.material_override = material
	if material is StandardMaterial3D and material.albedo_color.a < 1.0:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node


static func box(parent: Node3D, size: Vector3, at: Vector3, color: Color) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	return add(parent, mesh, at, mat(color))


static func ball(parent: Node3D, radius: float, at: Vector3, color: Color) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 20
	mesh.rings = 10
	return add(parent, mesh, at, mat(color))


static func tube(parent: Node3D, top: float, bottom: float, height: float, at: Vector3, color: Color) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = height
	mesh.radial_segments = 20
	return add(parent, mesh, at, mat(color))


static func pill(parent: Node3D, radius: float, height: float, at: Vector3, color: Color) -> MeshInstance3D:
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = height
	mesh.radial_segments = 18
	mesh.rings = 6
	return add(parent, mesh, at, mat(color))


static func pivot(parent: Node3D, at: Vector3) -> Node3D:
	var node := Node3D.new()
	node.position = at
	parent.add_child(node)
	return node


## A cloud: soft puffs that swell and thin out.
static func puff(parent: Node3D, at: Vector3, color: Color, count := 40) -> void:
	var key := "puff" + color.to_html()
	if not _materials.has(key):
		var soft := GradientTexture2D.new()
		soft.fill = GradientTexture2D.FILL_RADIAL
		soft.fill_from = Vector2(0.5, 0.5)
		soft.fill_to = Vector2(0.5, 0.02)
		soft.gradient = Gradient.new()
		soft.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.7), Color(0.97, 0.97, 1.0, 0.55), Color(0.9, 0.9, 1.0, 0)])
		soft.gradient.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		var m := StandardMaterial3D.new()
		m.albedo_color = color
		m.albedo_texture = soft
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		# Without this a speck that is not born yet, of no size and no colour,
		# is drawn full size as a black dot.
		m.billboard_keep_scale = true
		_materials[key] = m
	var p := CPUParticles3D.new()
	p.mesh = QuadMesh.new()
	p.mesh.size = Vector2(0.4, 0.4)
	p.material_override = _materials[key]
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.position = at
	p.amount = count
	p.lifetime = 1.2
	p.one_shot = true
	p.explosiveness = 0.93
	p.direction = Vector3.UP
	p.spread = 85.0
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 3.0
	p.damping_min = 1.0
	p.damping_max = 2.5
	p.gravity = Vector3(0, -1.6, 0)
	p.angle_max = 360.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.5
	var swell := Curve.new()
	swell.add_point(Vector2(0, 0.35))
	swell.add_point(Vector2(0.25, 0.9))
	swell.add_point(Vector2(1, 1))
	p.scale_amount_curve = swell
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.9), Color(1, 1, 1, 0)])
	fade.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	p.color_ramp = fade
	parent.add_child(p)
	p.emitting = true
	p.finished.connect(p.queue_free)
