## A whole plush: the body with every limb attached.
## Add this script to a Node3D, set Animal (for example "house-cat") and press play.
##   $Plush.animate("Walk, happy")     # 1,184 animations: see animation_names()
##   $Plush.animate("")                # stop
##   $Plush.pieces["front_L"].toe("t0", 40.0)
##   $Plush.body.joint("tail1", 20.0)
class_name PlushAnimal
extends Node3D

@export var animal := "house-cat"
@export_dir var glb_folder := "res://plush-limbs/glb"
@export_range(0, 32) var fur_layers := 10

@export_file("*.json") var animation_file := "res://plush-limbs/animations.json"
@export var start_animation := "Breathe"

signal animation_finished(animation_name: String)

const WING := ["wing", "fin", "flipper", "flap", "cloak", "leaf", "swimm", "crest"]

var body: PlushLimb
var pieces := {}
var _lib := {}
var _roles := {}
var _now := {}
var _height := 2.0
var _add := {}
var _touched := {}


func _ready() -> void:
	if FileAccess.file_exists(animation_file):
		_lib = JSON.parse_string(FileAccess.get_file_as_string(animation_file))
	build(animal)
	if start_animation != "" and not _lib.is_empty():
		animate(start_animation)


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
	_sort_roles()
	_touched = {}
	var box := (body.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.get_aabb()
	_height = box.end.y


## Every name you can give to animate().
func animation_names() -> PackedStringArray:
	var out := PackedStringArray()
	for move: String in _lib.get("moves", {}):
		for mood: String in _lib["moods"]:
			out.append(move if mood == "Normal" else move + ", " + mood.to_lower())
	return out


## Play one, for example "Jump" or "Jump, silly". An empty name stops.
func animate(animation_name: String, speed := 1.0) -> void:
	_now = {}
	_settle({})
	if animation_name == "":
		body.transform = Transform3D.IDENTITY
		return
	var cut := animation_name.rfind(", ")
	var move := animation_name if cut < 0 else animation_name.left(cut)
	var mood := "Normal" if cut < 0 else animation_name.substr(cut + 2).capitalize()
	if not _lib.get("moves", {}).has(move) or not _lib["moods"].has(mood):
		push_warning("No animation called " + animation_name)
		return
	_now = {"name": animation_name, "move": _lib["moves"][move], "mood": _lib["moods"][mood], "t": 0.0, "speed": speed * float(_lib["moods"][mood]["speed"])}


func _process(delta: float) -> void:
	if _now.is_empty():
		return
	_now["t"] += delta * _now["speed"]
	var p: float = _now["t"] / float(_now["move"]["dur"])
	if p >= 1.0:
		if int(_now["move"]["loop"]) == 1:
			p = fmod(p, 1.0)
		else:
			var done: Dictionary = _now
			if int(done["move"]["loop"]) == 2:
				pose_at(done["move"], done["mood"], 1.0)
			else:
				animate("")
			_now = {}
			animation_finished.emit(done["name"])
			return
	pose_at(_now["move"], _now["mood"], p)


## Put the plush at one moment (0 to 1) of a move.
func pose_at(move: Dictionary, mood: Dictionary, p: float) -> void:
	_add = {}
	var root := {"x": 0.0, "y": float(mood.get("low", 0.0)), "z": 0.0, "p": 0.0, "r": 0.0, "w": 0.0, "k": 1.0}
	for c: Array in move["ch"]:
		_channel(c, float(mood["size"]), p, root)
	for c: Array in mood.get("add", []):
		_channel(c, 1.0, p, root)
	for h: Array in mood.get("hold", []):
		_channel([h[0], h[1], "k", [[0, h[2]], [1, h[2]]]], 1.0, p, root)
	_settle(_add)
	for key: Array in _add:
		var v: Array = _add[key]
		if key[1] in ["lid0", "lid1"]:
			v[0] = clampf(v[0], -26.0, 66.0)
		key[0].offset_joint(key[1], v[0], v[1], v[2], v[3])
	_touched = _add
	var turn := Basis.from_euler(Vector3(deg_to_rad(root["p"]), deg_to_rad(root["w"]), -deg_to_rad(root["r"])), EULER_ORDER_YXZ)
	var middle := Vector3(0, _height * 0.5, 0)
	var size: float = maxf(0.001, root["k"])
	body.transform = Transform3D(turn.scaled(Vector3.ONE * size), Vector3(root["x"], root["y"], root["z"]) * _height + middle - turn * middle * size)


func _settle(keep: Dictionary) -> void:
	for key: Array in _touched:
		if not keep.has(key):
			key[0].offset_joint(key[1], 0.0, 0.0, 0.0, 0.0)
	if keep.is_empty():
		_touched = {}


func _value(c: Array, p: float, lag := 0.0) -> float:
	var v: Array = c[3]
	if c[2] == "s":
		return v[0] * sin(TAU * (p * v[1] + v[2] - lag)) + v[3]
	if c[2] == "b":
		return v[0] * absf(sin(PI * v[1] * p))
	var i := 0
	while i < v.size() - 2 and p > v[i + 1][0]:
		i += 1
	var u := clampf((p - v[i][0]) / maxf(0.000001, v[i + 1][0] - v[i][0]), 0.0, 1.0)
	return lerpf(v[i][1], v[i + 1][1], u * u * (3.0 - 2.0 * u))


func _bend(limb: PlushLimb, bone: String, axis: int, v: float) -> void:
	if limb == null or bone == "" or v == 0.0 or limb.skeleton.find_bone(bone) < 0:
		return
	var key := [limb, bone]
	if not _add.has(key):
		_add[key] = [0.0, 0.0, 0.0, 0.0]
	_add[key][axis] += v


func _sort_roles() -> void:
	_roles = {"legs": [], "front": [], "back": [], "wings": [], "tailfin": [], "parts": [], "tail": [], "spine": [], "dangle": [], "face": pieces.get("head")}
	for key: String in pieces:
		var limb: PlushLimb = pieces[key]
		var bones := limb.joint_names()
		if key.begins_with("head") or bones.is_empty():
			continue
		var label := String(limb.info().get("part", "")).to_lower()
		var down := limb.joint_direction(bones[0])
		var e := {"limb": limb, "bones": bones, "side": 1 if key.contains("_R") else 0, "hang": absf(down.y) > 0.6, "z": limb.get_parent().transform.origin.z, "i": 0}
		if key.begins_with("tail"):
			_roles["tailfin"].append(e)
		elif key.begins_with("part"):
			_roles["parts"].append(e)
		elif WING.any(func(w: String) -> bool: return label.contains(w)):
			_roles["wings"].append(e)
		else:
			_roles["legs"].append(e)
	for side in 2:
		var row: Array = _roles["legs"].filter(func(e: Dictionary) -> bool: return e["side"] == side)
		row.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["z"] > b["z"])
		for i in row.size():
			row[i]["i"] = i
			_roles["front" if i == 0 and _roles["legs"].size() > 2 else "back"].append(row[i])
	_roles["arms"] = _roles["front"] if _roles["front"].size() > 0 else _roles["wings"].slice(0, 2)
	for bone: String in body.joint_names():
		if bone.length() > 1 and bone[0] == "b" and bone.substr(1).is_valid_int():
			_roles["spine"].append(bone)
		elif bone.begins_with("tail"):
			_roles["tail"].append(bone)
		elif bone.begins_with("tf") or bone == "ab2" or bone == "neck2":
			_roles["dangle"].append([body, bone])
	if _roles["face"]:
		for bone: String in _roles["face"].joint_names():
			for start: String in ["trunk", "floppynose", "swingingnose", "bendysnoot", "ant", "feeler", "longantenna", "ribbonwhisker", "ponytail"]:
				if bone.begins_with(start):
					_roles["dangle"].append([_roles["face"], bone])
					break


func _channel(c: Array, size: float, p: float, root: Dictionary) -> void:
	var t: String = c[0]
	var ax: String = c[1]
	var a: int = {"c": 0, "s": 1, "t": 2}.get(ax, 0)
	var f: PlushLimb = _roles.get("face")
	var v := 0.0
	if c[2] != "g":
		v = _value(c, p)
		if not (ax == "k" or (t == "root" and ax in ["p", "w"] and c[2] == "k")):
			v *= size
	match t:
		"root":
			if ax == "k":
				root["k"] = v
			else:
				root[ax] += v
		"legs":
			for e: Dictionary in _roles["legs"]:
				if c[2] != "g":
					_bend(e["limb"], e["bones"][0], a, v * (1.0 if e["hang"] else 0.4))
					continue
				var g: Array = c[3]
				var i: int = e["i"]
				var side: int = e["side"]
				var phase: float = {"gallop": (i % 2) * 0.45 + side * 0.1, "together": (i % 2) * 0.12, "crawl": i * 0.25 + side * 0.5}.get(g[3], ((i + side) % 2) * 0.5)
				var x := TAU * (p * float(g[2]) + phase)
				var swing := sin(x) * float(g[0]) * size
				var lift := maxf(0.0, cos(x)) * float(g[1]) * size
				if e["hang"]:
					_bend(e["limb"], e["bones"][0], 0, -swing)
					_bend(e["limb"], e["bones"][1], 0, swing * 0.7 + lift)
				else:
					_bend(e["limb"], e["bones"][0], 1, (1.0 if side == 1 else -1.0) * swing * 0.8)
					_bend(e["limb"], e["bones"][0], 0, -lift * 0.55)
		"arms", "armL", "armR":
			for e: Dictionary in _roles["arms"]:
				if t != "arms" and (t == "armR") != (e["side"] == 1):
					continue
				_bend(e["limb"], e["bones"][0], a, v * (1.0 if e["hang"] else 0.45))
		"handL", "handR":
			for e: Dictionary in _roles["arms"]:
				if (t == "handR") == (e["side"] == 1) and e["bones"].size() > 1:
					_bend(e["limb"], e["bones"][1], a, v)
		"backs":
			for e: Dictionary in _roles["back"]:
				_bend(e["limb"], e["bones"][0], a, v * (1.0 if e["hang"] else 0.4))
		"toes", "toesL":
			for e: Dictionary in _roles["legs"]:
				if t == "toes" or e["side"] == 0:
					for bone: String in e["bones"]:
						if bone.length() == 3 and bone[0] == "t":
							_bend(e["limb"], bone, a, v)
		"wings":
			for e: Dictionary in _roles["wings"]:
				_bend(e["limb"], e["bones"][0], a, v)
				if e["bones"].size() > 1:
					_bend(e["limb"], e["bones"][1], a, v * 0.35)
		"tail":
			for i in _roles["tail"].size():
				_bend(body, _roles["tail"][i], a, v * (0.45 + 0.3 * i) * (1.0 if c[2] == "s" else 0.5))
			for d: Array in _roles["dangle"]:
				_bend(d[0], d[1], a, v * 0.3)
			for e: Dictionary in _roles["parts"]:
				for bone: String in e["bones"].slice(0, 6):
					_bend(e["limb"], bone, a, v * 0.16)
		"tailfin":
			for e: Dictionary in _roles["tailfin"]:
				for i in mini(3, e["bones"].size()):
					_bend(e["limb"], e["bones"][i], a, (_value(c, p, i * 0.12) * size if c[2] == "s" else v) * 0.45)
		"spine":
			for i in range(1, _roles["spine"].size()):
				_bend(body, _roles["spine"][i], a, _value(c, p, i * 0.13) * size if c[2] == "s" else v * 0.6)
			if _roles["spine"].is_empty() and _roles["tailfin"].size() > 0:
				_bend(body, "belly", a, v * 0.35)
				_bend(body, "chest", a, -v * 0.5)
		"neck":
			_bend(body, "neck", a, v * 0.75)
			_bend(f, "head", a, v * 0.35)
		"head":
			if f:
				_bend(f, "head", a, v)
			else:
				_bend(body, "neck", a, v * 0.6)
		"jaw":
			_bend(f, "jaw", a, maxf(-4.0, v))
		"tongue":
			_bend(f, "ton1", a, v)
			_bend(f, "ton2", a, v)
		"lids", "lidL", "lidR":
			if t != "lidR":
				_bend(f, "lid0", a, v / size)
			if t != "lidL":
				_bend(f, "lid1", a, v / size)
		"eyes":
			_bend(f, "eye0", a, v)
			_bend(f, "eye1", a, v)
		"brows":
			if ax == "c":
				_bend(f, "brow0", 3, -v * 0.007)
				_bend(f, "brow1", 3, -v * 0.007)
			else:
				_bend(f, "brow0", a, -v * 1.3)
				_bend(f, "brow1", a, v * 1.3)
		"ears", "earL", "earR":
			if t != "earR":
				_bend(f, "ear1a", a, v)
				_bend(f, "ear1b", a, v * 0.6)
			if t != "earL":
				_bend(f, "ear-1a", a, -v if a == 1 else v)
				_bend(f, "ear-1b", a, (-v if a == 1 else v) * 0.6)
		_:
			_bend(body, t, a, v)


## Play the simple clip stored in each part: Wiggle, Curl or Splay.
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
