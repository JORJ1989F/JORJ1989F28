## A whole plush: the body with every limb attached.
## Add this script to a Node3D, set Animal (for example "house-cat") and press play.
##   $Plush.play("Wiggle")
##   $Plush.pieces["front_L"].toe("t0", 40.0)
##   $Plush.body.joint("tail1", 20.0)
class_name PlushAnimal
extends Node3D

@export var animal := "house-cat"
@export_dir var glb_folder := "res://plush-limbs/glb"
@export_range(0, 32) var fur_layers := 10

var body: PlushLimb
var pieces := {}


func _ready() -> void:
	build(animal)


func build(id: String) -> void:
	for child in get_children():
		child.queue_free()
	pieces.clear()
	animal = id
	body = _limb(id + "_body", fur_layers)
	if body == null:
		return
	add_child(body)
	for socket: Dictionary in body.info().get("sockets", []):
		var tag: String = {"left": "_L", "right": "_R"}.get(socket["side"], "")
		var file: String = id + "_" + socket["slot"]
		var limb := _limb(file + tag, ceili(fur_layers * 0.6))
		if limb == null:
			limb = _limb(file, ceili(fur_layers * 0.6))
		if limb == null:
			continue
		var p: Array = socket["position"]
		var r: Array = socket["rotation"]
		var size: float = socket["scale"]
		var turn := Basis(Quaternion(r[0], r[1], r[2], r[3]).normalized())
		var s: Array = limb.info().get("socket", [0, 0, 0])
		var place := Transform3D(turn.scaled(Vector3.ONE * size), Vector3(p[0], p[1], p[2]) - turn * (Vector3(s[0], s[1], s[2]) * size))
		var joint := BoneAttachment3D.new()
		body.skeleton.add_child(joint)
		joint.bone_name = socket["joint"]
		joint.add_child(limb)
		limb.transform = body.skeleton.get_bone_global_rest(joint.bone_idx).affine_inverse() * place
		var key: String = socket["slot"] + tag
		var n := 2
		while pieces.has(key):
			key = socket["slot"] + tag + str(n)
			n += 1
		pieces[key] = limb


func play(clip: String) -> void:
	body.play(clip)
	for limb: PlushLimb in pieces.values():
		limb.play(clip)


func _limb(file: String, layers: int) -> PlushLimb:
	var path := glb_folder.path_join(file + ".glb")
	if not ResourceLoader.exists(path):
		return null
	var limb := PlushLimb.new()
	limb.fur_layers = layers
	limb.load_model(load(path))
	return limb
