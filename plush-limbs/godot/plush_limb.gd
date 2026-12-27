## Add this script to a Node3D, pick a .glb from the glb folder, and press play.
##   $Paw.toe("t0", 40.0, 10.0)        # curl and spread one toe (its bone names start with t0)
##   $Paw.joint("t0b", 35.0)           # bend one joint
##   $Paw.play("Wiggle")               # Wiggle, Curl or Splay
class_name PlushLimb
extends Node3D

@export var model: PackedScene
@export_range(0, 32) var fur_layers := 14
@export var tint := Color.WHITE

const FUR := preload("plush_fur.gdshader")
const STRANDS := preload("plush_strands.png")

var skeleton: Skeleton3D
var player: AnimationPlayer
var _root: Node


func _ready() -> void:
	if model:
		load_model(model)


func load_model(scene: PackedScene) -> void:
	var limb := scene.instantiate()
	add_child(limb)
	_root = limb
	skeleton = limb.find_children("*", "Skeleton3D", true, false)[0]
	var players := limb.find_children("*", "AnimationPlayer", true, false)
	player = players[0] if players.size() > 0 else null
	for mesh: MeshInstance3D in limb.find_children("*", "MeshInstance3D", true, false):
		_add_fur(mesh)


func _add_fur(source: MeshInstance3D) -> void:
	for i in range(fur_layers + 1):
		var shell := source if i == 0 else source.duplicate() as MeshInstance3D
		if i > 0:
			source.get_parent().add_child(shell)
			shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface in source.mesh.get_surface_count():
			var part := source.mesh.surface_get_material(surface)
			var pile := pile_of(part)
			if pile <= 0.0:
				if part is StandardMaterial3D:
					part.vertex_color_use_as_albedo = true
				continue
			var fur := ShaderMaterial.new()
			fur.shader = FUR
			fur.set_shader_parameter("layer", float(i) / max(1, fur_layers))
			fur.set_shader_parameter("pile", pile)
			fur.set_shader_parameter("strand_scale", 1.5 if pile > 0.02 else 3.0)
			fur.set_shader_parameter("strands", STRANDS)
			fur.set_shader_parameter("tint", tint)
			shell.set_surface_override_material(surface, fur)


## Pile length is stored with each material in the .glb.
func pile_of(material: Material) -> float:
	if material and material.has_meta("extras"):
		return float(material.get_meta("extras").get("pile", 0.0))
	return 0.05 if material and material.resource_name in ["Fur", "Feathers", "Leg fluff", "Foot"] else 0.0


## Your own pose for each joint is kept; animations are added on top of it.
var _pose := {}
var _extra := {}


## Bend one joint, in degrees.
func joint(bone_name: String, curl := 0.0, spread := 0.0, twist := 0.0) -> void:
	_pose[bone_name] = Vector3(curl, spread, twist)
	_apply(bone_name)


func offset_joint(bone_name: String, curl: float, spread: float, twist: float, rise: float) -> void:
	_extra[bone_name] = [Vector3(curl, spread, twist), rise]
	_apply(bone_name)


func joint_names() -> Array[String]:
	var out: Array[String] = []
	for bone in skeleton.get_bone_count():
		out.append(skeleton.get_bone_name(bone))
	return out


## Which way a joint points when nothing is bent.
func joint_direction(bone_name: String) -> Vector3:
	var bone := skeleton.find_bone(bone_name)
	var kids := skeleton.get_bone_children(bone)
	return skeleton.get_bone_rest(kids[0]).origin.normalized() if kids.size() > 0 else Vector3.BACK


func _apply(bone_name: String) -> void:
	var extra: Array = _extra.get(bone_name, [Vector3.ZERO, 0.0])
	var angles: Vector3 = _pose.get(bone_name, Vector3.ZERO) + extra[0]
	var curl := angles.x
	var spread := angles.y
	var twist := angles.z
	var bone := skeleton.find_bone(bone_name)
	if bone < 0:
		push_warning("No joint called " + bone_name)
		return
	var tail := Vector3.FORWARD
	var kids := skeleton.get_bone_children(bone)
	if kids.size() > 0:
		tail = skeleton.get_bone_rest(kids[0]).origin.normalized()
	else:
		tail = skeleton.get_bone_rest(bone).origin.normalized()
	var side := Vector3.UP.cross(tail)
	var axes: Dictionary = info().get("axes", {})
	if axes.has(bone_name):
		var x: Array = axes[bone_name]
		side = Vector3(x[0], x[1], x[2])
		tail = Vector3(x[3], x[4], x[5])
	side = Vector3.RIGHT if side.length() < 0.35 else side.normalized()
	var up := tail.cross(side).normalized()
	skeleton.set_bone_pose_rotation(bone, Quaternion(up, deg_to_rad(spread)) * Quaternion(side, deg_to_rad(curl)) * Quaternion(tail, deg_to_rad(twist)))
	skeleton.set_bone_pose_position(bone, skeleton.get_bone_rest(bone).origin + Vector3.UP * float(extra[1]))


## Curl and spread a whole toe or finger: every joint whose name starts with prefix.
func toe(prefix: String, curl := 0.0, spread := 0.0) -> void:
	var first := true
	for bone in skeleton.get_bone_count():
		var bone_name := skeleton.get_bone_name(bone)
		if bone_name.begins_with(prefix):
			joint(bone_name, curl, spread if first else 0.0)
			first = false


func play(clip: String) -> void:
	if player and player.has_animation(clip):
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		player.play(clip)


## Facts stored in the .glb: animal, part, socket and, for bodies, the sockets for limbs.
func info() -> Dictionary:
	for node: Node in [_root] + _root.find_children("*", "", true, false):
		if node.has_meta("extras") and node.get_meta("extras").has("socket"):
			return node.get_meta("extras")
	return {}
