extends SceneTree
## Leaves shifts running unattended (guests order, give up, leave, new ones arrive) and logs
## memory every 20 s, to catch anything that keeps growing over many shifts.
## godot --path . --rendering-method gl_compatibility -s tests/soak.gd -- <minutes>
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var minutes := float(args[0]) if args.size() > 0 else 10.0
	await process_frame
	var save = root.get_node("/root/Save")
	save.birth_year = 1995
	save.trained = true
	save.gift_day = save.day_key()
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	for i in 20:
		await process_frame
	main._close_overlay()
	main.start_shift()
	var t0 := Time.get_ticks_msec()
	var next := 0.0
	var shifts := 1
	while (Time.get_ticks_msec() - t0) / 60000.0 < minutes:
		await process_frame
		var el := (Time.get_ticks_msec() - t0) / 1000.0
		if el >= next:
			next += 20.0
			print("t=%4ds shifts=%d nodes=%d objects=%d resources=%d mem=%.1fMB video=%.1fMB tex=%.1fMB buf=%.1fMB" % [int(el), shifts,
				Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_COUNT),
				Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),
				Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
				Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
		if not main.in_shift:
			# the shift ended: score card is up; go straight into the next one
			await create_timer(1.5).timeout
			main.start_shift()
			shifts += 1
	quit()
