extends "res://tests/app_test.gd"
## Plays drinks by itself so Movie Maker can record them as a Short or Reel.
## tools/make_shorts.py runs it, for example:
##   godot --path godot --rendering-method gl_compatibility --write-movie clip.avi --fixed-fps 30 \
##     --resolution 1280x720 res://tests/promo.tscn -- --format=guest --drinks=mojito,margarita --stats=clip.json
## Formats, so the feed isn't the same video every time:
##   pov        the classic: your own view behind the bar, with the game screen
##   guest      a guest at the bar orders, you make it, it slides to them ("One Mojito, please!")
##   cinematic  no game screen, film-style angles: wide rooftop, side of the bar, close-ups of the pour
##   learn      one drink, each step written out as it happens, the home recipe at the end
##   mistake    one drink made with one deliberate mistake (wrong garnish, ice or rim) for
##              bartenders to spot in the comments; the answer goes to the stats file
##   guess      guess the cocktail: no name anywhere, only the ingredients as they go in; the
##              name is revealed on the finished drink at the end
##   day1       half of "Day 1 vs Day 30": one drink, slow and way over the line (steam out of the ears)
##   day30      the other half: the same drink, fast and perfect, for the secret Legendary Serve
##   regulars   comedy: guests every bartender knows ("Strong, but not too strong")
##   abc        "Only one is right": the same drink three times, two with one thing wrong (A, B, C);
##              each finished glass gets a close-up ("abc" events) for the 3-way split screen
##   tier       "Tier list": several different drinks, each finished glass gets the same close-up
##              as abc, for a ranking edit
##   whatif     "What happens if...": way too much spirit (steam out of the ears), far too little
##              (a green "yuck"), then a flawless fast drink for the secret Legendary Serve.
##              Narration lines go to the stats file as "vo" events for the voiceover.
## It writes what was made and a timeline of lines to show (who says what, which step) to the
## stats file, and quits.

var opts := {"drinks": "mojito,margarita", "theme": "warm", "skin": "steel", "bartender": "remy",
	"stats": "", "format": "pov", "portrait": "0", "venue": "rooftop", "mocktail": "0"}
var pcam: Camera3D
## portrait clips (9:16 straight from the game, no blurred box): your own view through a camera
## riding on the game's camera, with the screen's buttons and texts off (the edit adds its own)
var portrait := false
var povcam: Camera3D
var events: Array = [] ## {"at": seconds into the video, "end": seconds, "kind": "say"/"step", "text": ...}
var _frame0 := 0
var _last_step := -2
var _shot := ""
var _shot_t := 0.0
var _shot_len := 3.0
var _alt := 0
var _serving_to := -1
var _close: Node3D = null ## the finished glass, for the close-up at the end of a mistake clip
var _face_gi := 1 ## the guest the "face" shot looks at (their reaction to the drink)
var _later_vo: Array = [] ## regulars: narration still to come for this drink, said at the shake
## whatif: [narration before the drink, ml over the line on every pour, narration after]
## (the script Shubham approved on 2026-11-16, for a Cosmopolitan, a Margarita and a Daiquiri)
const WHATIF_INTRO := "What happens if you serve a really bad drink in this bartender game?"
const WHATIF := [
	["First guest wants %s. Let's go heavy on the vodka... way past the line. Shake it, strain it, serve it.", 24.0,
		"Uh oh. Look at that face. Steam, right out of the ears! That's what too strong looks like."],
	["Next, %s. This time I'll barely pour the tequila. Way under.", -22.0,
		"Yeah... that's a no. One sip and they're done."],
	["Now let's do it properly. Right glass, perfect pours, under thirty seconds...", 0.0,
		"The secret Legendary Serve! Confetti, big tips, and the whole bar cheers."],
]
const WHATIF_END := "Can you unlock it? Bartender: Cocktail Academy. Free on Google Play."
## regulars: the narrator over each guest (approved 2026-11-16, for a Sidecar then a Spritz)
## [order line index, narration with the order, narration while making, after line index, narration after]
const REGULARS_SCRIPT := [
	[1, "Every bar has these guests. First, the surprise me... who knows exactly what they want.",
		["So, one %s. Brandy, triple sec, fresh lemon.", "Sugar on the rim, shake it hard, and strain it nice and clean."],
		1, "Then there's the regular who's always paying next week."],
	[0, "And this one. Strong, but not too strong. Sure.",
		["Ice, red bitter, sparkling wine, a splash of soda. Easy."],
		3, "And the classic. Can it look exactly like the photo?"],
]
## abc: per drink, the three versions [wrong choices]; {} is the right one. Never the same
## slot twice in a row is up to the drinks list; the answer letter goes to the stats file.
const ABC := {
	"mojito": [{"garnish": "olive"}, {}, {"ice": "big"}],
	"margarita": [{}, {"garnish": "cherry"}, {"ice": "crushed"}],
	"negroni": [{"ice": "crushed"}, {"garnish": "olive"}, {}],
	"old_fashioned": [{"garnish": "lime_wheel"}, {}, {"ice": "crushed"}],
	"espresso_martini": [{"garnish": "cherry"}, {"garnish": "mint_sprig"}, {}],
}
const REGULARS_END := "Which one is yours? Bartender: Cocktail Academy. Free on Google Play."

## Camera spots around the bar: [from, to, look at, fov]. The camera drifts from "from" to "to"
## over the shot, so nothing is ever a dead still.
const SHOTS := {
	"wide": [Vector3(0.9, 1.65, -4.6), Vector3(0.35, 1.45, -2.9), Vector3(0.0, 1.25, -0.4), 50.0],
	"side": [Vector3(2.05, 1.5, -1.2), Vector3(1.75, 1.42, -1.1), Vector3(0.0, 1.2, -0.85), 42.0],
	"side_l": [Vector3(-2.0, 1.48, -1.15), Vector3(-1.7, 1.4, -1.05), Vector3(0.1, 1.22, -0.85), 42.0],
	"top": [Vector3(-0.05, 1.8, -1.3), Vector3(-0.05, 1.68, -1.22), Vector3(0.0, 1.12, -0.89), 40.0],
	"low": [Vector3(-0.8, 1.27, -1.22), Vector3(-0.7, 1.26, -1.15), Vector3(0.0, 1.18, -0.88), 36.0],
	# over the guest's head (not through it), so their raised glass never covers the bartender
	# (aimed a little high, so the guest's own hands resting on the bar stay out of the picture)
	"guest1": [Vector3(-0.15, 2.08, -2.15), Vector3(-0.12, 2.04, -2.0), Vector3(0.05, 1.5, 0.0), 48.0],
	"guest2": [Vector3(0.75, 2.08, -2.15), Vector3(0.72, 2.04, -2.0), Vector3(-0.05, 1.5, 0.0), 48.0],
	"slide1": [Vector3(-1.95, 1.3, -1.0), Vector3(-1.8, 1.28, -1.02), Vector3(-0.45, 1.15, -1.15), 38.0],
	"slide2": [Vector3(1.95, 1.3, -1.0), Vector3(1.8, 1.28, -1.02), Vector3(0.45, 1.15, -1.15), 38.0],
}
const ORDER_LINES := ["Can I get %s, please?", "I'll have %s.", "I'd love %s!", "Could you make me %s?"]
const THANKS := ["Perfect, thank you!", "Wow, that looks amazing!", "Now that's a %s!", "Cheers!"]
## Spot-the-mistake drinks: drink id -> [step type, wrong value, the answer for the comments].
const MISTAKES := {
	"negroni": ["garnish", "olive", "A Negroni gets an orange twist, never an olive."],
	"margarita": ["rim", "sugar", "A Margarita gets a salt rim, not sugar."],
	"espresso_martini": ["garnish", "cherry", "An Espresso Martini gets three coffee beans on the foam, not a cherry."],
	"old_fashioned": ["ice", "crushed", "An Old Fashioned sits on one big cube. Crushed ice melts fast and waters it down."],
	"mojito": ["garnish", "olive", "A Mojito is topped with a mint sprig, not an olive."],
}
## Guests every bartender knows: what they say when ordering, and after.
const REGULAR_ORDERS := ["%s. Strong. But not too strong.", "Surprise me! ...Actually, just %s.",
	"%s please. I've been waving for ages.", "%s. My friends are on the way. All twelve of them."]
const REGULAR_AFTER := ["Hmm. Can I get it without ice?", "Can I pay next week?",
	"What's the Wi-Fi password?", "Can you make it look like the photo?"]


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and "=" in a:
			var k := a.substr(2, a.find("=") - 2)
			if opts.has(k):
				opts[k] = a.substr(a.find("=") + 1)
	Save.birth_year = 1995
	Save.trained = "--training" not in OS.get_cmdline_user_args()
	Save.shifts = 3
	Save.unlocked = Recipes.DRINKS.size()
	Save.mocktail = opts.mocktail == "1"
	Save.gift_day = Save.day_key() # no tips-jar popup over the clip
	Save.sound = true
	Save.bartender = opts.bartender
	Save.light_theme = opts.theme
	Save.tool_skin = opts.skin
	Save.venue = opts.venue
	main = load("res://scenes/main.tscn").instantiate()
	main.guests_leave = false # the clip serves the same seats
	add_child(main)
	pcam = Camera3D.new()
	add_child(pcam)
	portrait = opts.portrait == "1"
	if portrait:
		pcam.keep_aspect = Camera3D.KEEP_WIDTH
		povcam = Camera3D.new()
		povcam.keep_aspect = Camera3D.KEEP_WIDTH
		main.cam.add_child(povcam)
		main.quiet_lines = true
	await _frames(10)
	_frame0 = 0 # the movie starts on the very first frame
	main.start_shift()
	Ads.hide_banner()
	var f: String = opts.format
	var film := f != "pov"
	var ids: PackedStringArray = opts.drinks.split(",")
	if f in ["learn", "mistake", "guess", "day1", "day30", "abc"]:
		ids = ids.slice(0, 1)
	var versions: Array = []
	if f == "abc":
		versions = ABC.get(ids[0], [{"garnish": "olive"}, {}, {"ice": "crushed"}])
		ids = PackedStringArray([ids[0], ids[0], ids[0]])
	if f == "whatif":
		while ids.size() < 3:
			ids.append(["cosmopolitan", "margarita", "daiquiri"][ids.size()])
		ids = ids.slice(0, 3)
		_vo(WHATIF_INTRO, 3.6)
		await _secs(2.4)
	var answer := ""
	var made := []
	var coins0: int = Save.coins
	if f == "cinematic":
		_cut("wide", 3.2)
	await _secs(1.2 if not film else 0.4)
	for k in ids.size():
		var gi := 1 if k % 2 == 0 else 2
		if f == "whatif":
			gi = [1, 2, 0][k]
		if f == "abc":
			gi = [1, 2, 0][k]
			if versions[k].is_empty():
				answer = "ABC"[k]
		var g: Dictionary = main.guests[gi]
		if g.served:
			g.served.queue_free()
			g.served = null
		var d := Recipes.drink(ids[k])
		if f == "abc" and not versions[k].is_empty():
			# the game always shows the right glass, ice and garnish: the wrong version is the
			# recipe itself changed, like spot-the-mistake
			d = d.duplicate(true)
			for st in d.steps:
				if versions[k].has(st.t):
					st.v = versions[k][st.t]
		if f == "mistake" and MISTAKES.has(ids[k]):
			# the guest's copy of the recipe has one thing wrong, so the game makes it that way
			var m: Array = MISTAKES[ids[k]]
			d = d.duplicate(true)
			for st in d.steps:
				if st.t == m[0]:
					st.v = m[1]
			answer = m[2]
		g.order = d
		g.patience = 100.0
		if f == "day1":
			pour_extra = 24.0
		elif f == "day30":
			Save.made[d.id] = 5
			Save.best[d.id] = 3.0
		if f == "whatif":
			pour_extra = WHATIF[k][1]
			if k == 2:
				# the secret needs a drink you know by heart: no recipe card, every pour on the line
				Save.made[d.id] = 5
				Save.best[d.id] = 3.0
			_vo(WHATIF[k][0].replace("%s", _a(d.name)), 2.4)
			await _secs(0.4)
		elif f == "guest" or f == "mistake":
			_cut("guest%d" % gi, 2.6)
			_say(ORDER_LINES[(k + ids.size()) % ORDER_LINES.size()] % _a(d.name), 2.6)
			await _secs(2.6)
		elif f == "regulars":
			var rs: Array = REGULARS_SCRIPT[k % REGULARS_SCRIPT.size()]
			var line: String = REGULAR_ORDERS[rs[0]] % _a(d.name)
			# on the guest's face while they order, so you can see who's talking
			_face_gi = gi
			_cut("face", 3.6)
			_say(line.left(1).to_upper() + line.substr(1), 3.2)
			_vo(rs[1], 3.4)
			await _secs(3.6)
			_pov()
			# the making narration is spread over the drink: the first part now, the rest when
			# the shaking starts, so the voice keeps going instead of leaving a long gap
			var mk: Array = rs[2]
			_vo(String(mk[0]).replace("%s", d.name), 3.0)
			_later_vo = mk.slice(1)
		elif f == "cinematic" and k > 0:
			_cut("guest%d" % gi, 1.6)
			await _secs(1.6)
		else:
			await _secs(0.6)
		_last_step = -2
		_serving_to = -1
		await make(gi, false)
		if f == "whatif":
			pour_extra = 0.0
			_face_gi = gi
			_cut("face", 5.0 if k == 2 else 4.4)
			_vo(WHATIF[k][2], 2.2, 2.6 if k < 2 else 1.4)
			await _secs(5.0 if k == 2 else 4.4)
			_pov()
			if k == 2:
				_vo(WHATIF_END, 4.0, 0.2)
			made.append({"id": ids[k], "name": d.name, "method": d.get("method", ""), "home": d.get("home", [])})
			continue
		if f == "day1" or f == "day30":
			pour_extra = 0.0
			await _secs(1.2) # the drink lands first
			_face_gi = gi
			_cut("face", 4.6)
			events.append({"at": _now(), "end": _now() + 4.6, "kind": "react", "text": ""})
			await _secs(4.6)
			_pov()
			made.append({"id": ids[k], "name": d.name, "method": d.get("method", ""), "home": d.get("home", [])})
			continue
		if f == "guest":
			_say(THANKS[k % THANKS.size()].replace("%s", d.name), 2.0, 0.6)
		elif f == "regulars":
			var rs2: Array = REGULARS_SCRIPT[k % REGULARS_SCRIPT.size()]
			await _secs(1.4) # the drink lands first
			_face_gi = gi
			_cut("face", 3.6)
			_say(REGULAR_AFTER[rs2[3]], 2.6, 0.3)
			_vo(rs2[4], 3.0, 0.3)
			if k == ids.size() - 1:
				_vo(REGULARS_END, 4.0, 0.2)

		elif f == "learn":
			_say("Make it at home: full recipe in the caption", 2.6, 0.2)
		elif f == "guess":
			answer = d.name
		if f == "abc" or f == "tier":
			made.append({"id": ids[k], "name": d.name, "method": d.get("method", ""), "home": d.get("home", [])})
			await _secs(0.8)
			continue
		made.append({"id": ids[k], "name": d.name, "method": d.get("method", ""), "home": d.get("home", [])})
		# the last line needs to be read before the end card comes up
		await _secs((5.4 if k == ids.size() - 1 else 2.4) if film else 1.4)
	var stats := {"drinks": made, "coins": Save.coins - coins0, "served": main.shift_stats.served,
		"stars": main.shift_stats.stars, "perfect": main.shift_stats.perfect, "fails": fails,
		"format": f, "events": events, "length": _now(), "answer": answer}
	if opts.stats != "":
		var fl := FileAccess.open(opts.stats, FileAccess.WRITE)
		fl.store_string(JSON.stringify(stats))
		fl.close()
	print("PROMO DONE ", stats)
	get_tree().quit(1 if fails > 0 else 0)


## "a Mojito", "an Espresso Martini"
func _a(name: String) -> String:
	return ("an " if name.left(1).to_lower() in ["a", "e", "i", "o", "u"] else "a ") + name


func _now() -> float:
	return (Engine.get_process_frames() - _frame0) / 30.0


## A narration line for the voiceover (and its captions).
func _vo(text: String, secs: float, delay := 0.0) -> void:
	var at := _now() + delay
	for e in events:
		if e.kind == "vo":
			at = maxf(at, e.end + 0.1)
	events.append({"at": at, "end": at + secs, "kind": "vo", "text": text})


func _say(text: String, secs: float, delay := 0.0) -> void:
	var at := _now() + delay
	for e in events:
		at = maxf(at, e.end + 0.15) # one line at a time
	events.append({"at": at, "end": at + secs, "kind": "say", "text": text})


## Picks the camera for this moment. Runs before main's own _process each frame.
func _process(delta: float) -> void:
	if main == null or pcam == null:
		return
	var f: String = opts.format
	# a floating line over a close-up gets cut off at the edges (guess: it would say the name)
	main.quiet_lines = _shot != "" or f == "guess" or portrait
	# your own body is posed for your eyes only: seen from a guest's seat its arms float and
	# twist round the station, so outside shots leave it out
	main.hide_me = _shot != ""
	_shot_t += delta
	var cur: Dictionary = main.cur
	if not cur.is_empty() and cur.i != _last_step and cur.i >= 0 and cur.i < cur.drink.steps.size():
		_last_step = cur.i
		_on_step(cur)
	if not cur.is_empty() and cur.i >= cur.drink.steps.size() and _serving_to != cur.guest:
		# the drink is ready: watch it slide to the guest
		_serving_to = cur.guest
		if f == "learn":
			var st := events.filter(func(e): return e.kind == "step")
			if not st.is_empty():
				st[-1].end = _now()
			_cut("slide%d" % _serving_to, 3.0)
		elif f not in ["pov", "day1", "day30", "abc", "tier"]: # split screen: stay in your own view, no giant guest hands
			_cut("slide%d" % _serving_to if f == "cinematic" else "guest%d" % _serving_to, 3.2)
	# your bartender has no head in your own view; outside views need it back
	var sk: Skeleton3D = main.me.s
	sk.set_bone_pose_scale(People.bone(sk, "Neck"), Vector3.ONE * (0.001 if _shot == "" else 1.0))
	if _shot == "":
		if portrait:
			# a little wider than the game's own view, so hands and tools sit in the frame
			povcam.fov = main.cam.fov * 0.95
			povcam.make_current()
			main.hud.visible = false
			return
		main.cam.make_current()
		main.hud.visible = f in ["pov", "guest", "mistake", "regulars", "whatif", "day1", "day30"]
		return
	var k := clampf(_shot_t / _shot_len, 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	if _shot == "face":
		# from your side of the bar, close on the guest's face as they taste it
		var g: Dictionary = main.guests[_face_gi]
		var hp: Vector3 = main._head_pos(g) + Vector3(0, 0.02, 0)
		var cp2: Vector3 = hp + Vector3(lerpf(0.34, 0.24, k), 0.06, lerpf(1.15, 0.9, k))
		pcam.global_transform = Transform3D(Basis.looking_at(hp - cp2), cp2)
		pcam.fov = 50.0
		pcam.make_current()
		main.hud.visible = false
		return
	if _shot == "close" and is_instance_valid(_close):
		# from the guest's side of the bar, a little to the left, pushing in
		var gp := _close.global_position + Vector3(0, 0.07, 0)
		var dir := Vector3(-0.35, 0.0, -1.0).normalized()
		var cp: Vector3 = gp + dir * lerpf(0.5, 0.32, k) + Vector3(0, 0.12, 0)
		pcam.global_transform = Transform3D(Basis.looking_at(gp - cp), cp)
		pcam.fov = 40.0
		pcam.make_current()
		main.hud.visible = false
		return
	if not SHOTS.has(_shot):
		_shot = ""
		return
	var d: Array = SHOTS[_shot]
	var p: Vector3 = (d[0] as Vector3).lerp(d[1], k)
	pcam.global_transform = Transform3D(Basis.looking_at(d[2] - p), p)
	pcam.fov = d[3]
	pcam.make_current()
	main.hud.visible = false


## Spot-the-mistake and guess-the-cocktail: a slow close-up of the finished drink on the mat
## before it goes out.
func _before_serve() -> void:
	if opts.format == "abc" or opts.format == "tier":
		_close = main.glass_node
		_cut("close", 3.0)
		events.append({"at": _now(), "end": _now() + 3.0, "kind": "abc", "text": ""})
		await _secs(3.0)
		_pov()
		return
	if opts.format != "mistake" and opts.format != "guess":
		return
	_close = main.glass_node
	for e in events:
		if e.kind == "step" and e.end > _now():
			e.end = _now() # the last step's line ends here, so the question comes now
	_cut("close", 4.2)
	_say("Something here is wrong. Can you spot it?" if opts.format == "mistake" else "So... which cocktail is it?", 3.8, 0.3)
	await _secs(4.2)
	_pov()


func _between_steps() -> void:
	match opts.format:
		"learn":
			await _secs(1.3)
		"guess":
			await _secs(0.6)
		"day1":
			await _secs(1.1) # slow and unsure
		"cinematic", "guest", "regulars":
			await _secs(0.4)
		"mistake":
			await _secs(0.7)
		"abc", "tier":
			await _secs(0.3)


func _cut(shot: String, secs: float) -> void:
	_shot = shot
	_shot_t = 0.0
	_shot_len = secs


func _pov() -> void:
	_shot = ""


## A new step started: say what it is (learn) and choose the angle for it.
func _on_step(cur: Dictionary) -> void:
	var f: String = opts.format
	var s: Dictionary = cur.step if cur.has("step") else {}
	if s.is_empty():
		return
	if portrait and f not in ["learn", "guess"]:
		# portrait clips are cut by hand: where every step starts, to pick the best moments
		events.append({"at": _now(), "end": _now(), "kind": "mark", "text": s.t})
	if f == "learn" or f == "guess":
		var n := events.filter(func(e): return e.kind == "step").size() + 1
		if n > 1:
			events[-1].end = _now()
		events.append({"at": _now(), "end": _now() + 6.0, "kind": "step",
			"text": "Step %d: %s" % [n, Recipes.step_text(s, true)]})
	_alt += 1
	if not _later_vo.is_empty() and s.t in ["ice", "shake", "stir"]:
		_vo(_later_vo.pop_front(), 4.0)
	match f:
		"pov":
			_pov()
		"mistake":
			# a clear look at glass, rim, ice and garnish so the mistake can be seen
			# (shaking stays in your own view: from the side there is no bartender body shaking,
			# only guests' hands on the bar)
			if s.t in ["rim", "ice", "garnish"]:
				_cut("top" if s.t != "rim" else "low", 3.0)
			else:
				_pov()
		"abc", "tier":
			_pov()
		"guest", "regulars":
			# your own view all the way through the making: from outside there is no bartender
			# body that really shakes or muddles, so an outside angle would show idle hands
			_pov()
		"guess":
			# your own view for anything the hands do (from outside there is no bartender body
			# shaking or pouring), a look down at the glass for ice and garnish
			if s.t in ["ice", "garnish", "rim"]:
				_cut("top", 2.0)
			else:
				_pov()
		"learn":
			# close on the glass so every step is easy to see
			if s.t in ["layer", "flame"]:
				_cut("low", 4.0)
			elif s.t in ["pour", "top", "dash"]:
				_pov()
			elif s.t in ["shake", "stir"]:
				_cut("side", 3.0)
			else:
				_cut("top", 2.5)
		"cinematic":
			match s.t:
				"glass", "rim":
					_cut("side_l" if _alt % 2 == 0 else "side", 2.5)
				"pour", "top", "dash":
					_cut("low" if _alt % 2 == 0 else "top", 2.5)
				"shake":
					_cut("side", 3.0)
				"stir", "strain", "layer", "flame":
					_cut("low", 3.5)
				"blend":
					_cut("side", 3.0)
				_:
					_cut("top", 2.5)
