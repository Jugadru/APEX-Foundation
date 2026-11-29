extends SceneTree

const WHEELS = ["Wheel_L_F", "Wheel_L_R", "Wheel_R_F", "Wheel_R_R"]
const SOURCE_MESHES = [71, 71, 71, 46, 46, 47]

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var args := OS.get_cmdline_user_args()
    var copies := args[0].to_int() if args.size() > 0 else 1
    if copies < 1 or copies > 4:
        push_error("Grid size must be 1 to 4 copies of the six vehicles")
        quit(1)
        return

    var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"))
    for row in range(copies):
        for column in range(manifest.assets.size()):
            var asset: Dictionary = manifest.assets[column]
            var scene := load("res://" + asset.path) as PackedScene
            if scene == null:
                push_error("Missing imported scene: " + asset.id)
                quit(1)
                return
            var vehicle := scene.instantiate() as Node3D
            root.add_child(vehicle)
            vehicle.position = Vector3((column % 3 - 1) * 6.0, 0, (row * 2 +  floori(column / 3.0)) * 7.0)
            var meshes := vehicle.find_children("*", "MeshInstance3D", true, false)
            if meshes.size() != SOURCE_MESHES[column] or not verify_wheels(vehicle):
                push_error("Unexpected mesh or wheel hierarchy: " + asset.id)
                quit(1)
                return
    if DisplayServer.get_name() == "headless":
        print("STAGING_GRID vehicles=", copies * 6, " wheel_and_mesh_hierarchy=PASS")
        quit()
        return

    var environment := WorldEnvironment.new()
    environment.environment = Environment.new()
    environment.environment.background_mode = Environment.BG_COLOR
    environment.environment.background_color = Color("#263446")
    environment.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.environment.ambient_light_color = Color.WHITE
    environment.environment.ambient_light_energy = 0.55
    root.add_child(environment)
    var light := DirectionalLight3D.new()
    light.rotation_degrees = Vector3(-55, -30, 0)
    root.add_child(light)
    var center := Vector3(0, 0, (copies * 2 - 1) * 3.5)
    var camera := Camera3D.new()
    root.add_child(camera)
    camera.position = center + Vector3(5, 25 + copies * 2, 14)
    camera.look_at(center)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = maxf(24.0, 12.0 * copies)
    camera.current = true
    Engine.max_fps = 0
    for frame in range(20):
        await RenderingServer.frame_post_draw
    var samples: Array[float] = []
    for frame in range(120):
        var start := Time.get_ticks_usec()
        await RenderingServer.frame_post_draw
        samples.append((Time.get_ticks_usec() - start) / 1000.0)
    samples.sort()
    print("STAGING_GRID ", JSON.stringify({
        "vehicles": copies * 6, "frames": samples.size(),
        "median_ms": (samples[59] + samples[60]) / 2.0, "p95_ms": samples[113],
        "video_bytes": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),
        "buffer_bytes": Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED),
        "draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
    }))
    if args.size() > 1:
        var error := root.get_texture().get_image().save_png(args[1])
        if error != OK:
            push_error("Capture failed: " + error_string(error))
            quit(1)
            return
    quit()

func verify_wheels(vehicle: Node3D) -> bool:
    for wheel_name in WHEELS:
        var wheels := vehicle.find_children(wheel_name, "MeshInstance3D", true, false)
        if wheels.size() != 1 or (wheels[0] as MeshInstance3D).mesh == null:
            return false
    return true
