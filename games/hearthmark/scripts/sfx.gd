extends Node
## ---------------------------------------------------------------------------
## Sfx: sound effects and music.
##   sfx.play("coin")          plays sound/coin.wav, or the stand-in in sound/stand-in/
##   sfx.music("day")          fades to sound/music_day.ogg (or its stand-in)
## Stand-ins come from tools/standin_sound/make_standin_sound.py. A real sound
## with the same name in sound/ replaces its stand-in with no code changes.
## Volumes (0..1) come from the settings in main.gd.
## ---------------------------------------------------------------------------

var sfx_volume := 0.8
var music_volume := 0.6
var cache := {}        # name -> AudioStream (or null when missing)
var pool := []         # AudioStreamPlayers for effects
var next := 0
var tune: AudioStreamPlayer
var tune_name := ""
var fading: AudioStreamPlayer   # the old tune while it fades out
var air: AudioStreamPlayer      # background ambience: rain, birds, crickets
var air_name := ""
var last_played := {}  # name -> time, so one sound can't stack up in a single frame

func _ready() -> void:
	for i in 10:
		var p := AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)
	tune = AudioStreamPlayer.new()
	add_child(tune)
	fading = AudioStreamPlayer.new()
	add_child(fading)
	air = AudioStreamPlayer.new()
	add_child(air)

## Background ambience ("rain", "birds", "crickets" or "" for none).
func ambience(name: String) -> void:
	if name == air_name:
		return
	air_name = name
	air.stop()
	var s := stream("ambient_" + name) if name != "" else null
	if s == null:
		return
	if s is AudioStreamOggVorbis:
		s.loop = true
	air.stream = s
	air.volume_db = -40.0
	air.play()

func stream(name: String) -> AudioStream:
	if cache.has(name):
		return cache[name]
	var found: AudioStream = null
	for ext in [".wav", ".ogg"]:
		for dir in ["res://sound/", "res://sound/stand-in/"]:
			if found == null and ResourceLoader.exists(dir + name + ext):
				found = load(dir + name + ext)
	cache[name] = found
	return found

func linear_db(v: float) -> float:
	return linear_to_db(maxf(v, 0.0001))

## Plays a sound effect. `pitch_jitter` varies it a little so repeats don't drone.
func play(name: String, volume := 1.0, pitch_jitter := 0.06) -> void:
	if sfx_volume <= 0.001:
		return
	var now := Time.get_ticks_msec()
	if now - int(last_played.get(name, -1000)) < 40:
		return
	last_played[name] = now
	var s := stream(name)
	if s == null:
		return
	var p: AudioStreamPlayer = pool[next]
	next = (next + 1) % pool.size()
	p.stream = s
	p.volume_db = linear_db(volume * sfx_volume)
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()

## Switches the background tune ("" for silence), crossfading over a second.
func music(name: String) -> void:
	if name == tune_name:
		return
	tune_name = name
	if tune.playing:
		fading.stream = tune.stream
		fading.volume_db = tune.volume_db
		fading.play(tune.get_playback_position())
	tune.stop()
	var s := stream("music_" + name) if name != "" else null
	if s == null:
		return
	if s is AudioStreamOggVorbis:
		s.loop = true
	tune.stream = s
	tune.volume_db = -40.0
	tune.play()

func _process(delta: float) -> void:
	var want := linear_db(music_volume * 0.7)
	if tune.playing:
		tune.volume_db = move_toward(tune.volume_db, want, delta * 30.0)
	if air.playing:
		air.volume_db = move_toward(air.volume_db, linear_db(sfx_volume * 0.55), delta * 20.0)
	if fading.playing:
		fading.volume_db -= delta * 30.0
		if fading.volume_db < -40.0:
			fading.stop()
