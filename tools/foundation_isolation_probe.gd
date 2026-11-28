extends SceneTree
## Foundation disposable configuration/user-directory probe; never opens a real save.
const MARKER = "user://foundation_isolation_probe_v080.txt"
const KEYS = [
	"application/config/use_custom_user_dir",
	"application/config/custom_user_dir_name",
	"display/window/size/viewport_width",
	"display/window/size/viewport_height",
	"display/window/size/window_width_override",
	"display/window/size/window_height_override",
]

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var consumer = OS.get_environment("APEX_PROBE_CONSUMER")
	var phase = OS.get_environment("APEX_PROBE_PHASE")
	var token = "foundation-probe-v080-" + consumer
	if consumer not in ["core2", "hyper"] or phase not in ["write", "read"]:
		printerr("APEX_ISOLATION_FAIL invalid probe scope")
		quit(2)
		return
	var values: Dictionary = {}
	for key in KEYS:
		values[key] = ProjectSettings.get_setting(key)
	var controller = ProjectSettings.get_setting("apex2/primary_controller", null)
	var existed = FileAccess.file_exists(MARKER)
	if phase == "write":
		if existed:
			printerr("APEX_ISOLATION_FAIL marker already exists")
			quit(2)
			return
		var file = FileAccess.open(MARKER, FileAccess.WRITE)
		if file == null:
			printerr("APEX_ISOLATION_FAIL marker open")
			quit(2)
			return
		file.store_string(token)
		file.close()
	elif not existed:
		printerr("APEX_ISOLATION_FAIL marker absent")
		quit(2)
		return
	var observed = FileAccess.get_file_as_string(MARKER)
	if observed != token:
		printerr("APEX_ISOLATION_FAIL marker content")
		quit(2)
		return
	var version = Engine.get_version_info()
	print("APEX_ISOLATION_RESULT ", JSON.stringify({
		"consumer": consumer, "phase": phase,
		"version": [version["major"], version["minor"], version["patch"]],
		"status": version["status"], "settings": values, "controller": controller,
		"user_dir": OS.get_user_data_dir(), "marker_existed": existed, "marker_value": observed
	}))
	quit(0)
