extends Node
## ---------------------------------------------------------------------------
## Net: online co-op for up to 4 players, using Godot's ENet networking.
##
## How it works (host-authoritative):
##   * The host owns the save. Every rule runs on the host (actions.gd).
##   * A partner's button press becomes request(action, args) sent to the host.
##   * The host runs it, then sends the whole state back with push_state().
##   * Everyone sends their own position many times a second (pos()).
##   * Customers walk on the host; their positions are sent in crowd().
##
## Partners in different places connect over Tailscale (a free private
## network), so nobody has to open ports on their router. At Steam launch this
## file is where Steam's networking would plug in instead of ENet.
##
## This node must be named "Net" and sit under Main on every machine, because
## RPCs are matched by node path.
## ---------------------------------------------------------------------------

const PORT := 24680
const MAX_PLAYERS := 4
const STATE_INTERVAL := 0.5    # seconds between routine state updates

var game                        # main.gd
var peer_to_name := {}          # host only: ENet peer id -> player name
var send_timer := 0.0
var pos_timer := 0.0
var dirty := false              # host: state changed since the last push

## ENet doesn't run in a web browser, so co-op is desktop only.
func available() -> bool:
	return not OS.has_feature("web")

func active() -> bool:
	return multiplayer.multiplayer_peer != null and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer)

func is_client() -> bool:
	return active() and not multiplayer.is_server()

func _ready() -> void:
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(func(): game.connected())
	multiplayer.connection_failed.connect(func(): game.leave_session("Couldn't reach that address. Check it, and that you're both on Tailscale."))
	multiplayer.server_disconnected.connect(func(): game.leave_session("The host closed the store."))

## This machine's network addresses, to read out to a partner.
func local_addresses() -> Array:
	var out := []
	for ip in IP.get_local_addresses():
		if ip.count(".") == 3 and not ip.begins_with("127.") and not ip.begins_with("169.254."):
			out.append(ip)
	out.sort_custom(func(a, b): return a.begins_with("100.") and not b.begins_with("100."))
	return out

# ============================================================ starting and stopping

func host() -> bool:
	var p := ENetMultiplayerPeer.new()
	if p.create_server(PORT, MAX_PLAYERS - 1) != OK:
		return false
	multiplayer.multiplayer_peer = p
	return true

func join(address: String) -> bool:
	var p := ENetMultiplayerPeer.new()
	if p.create_client(address, PORT) != OK:
		return false
	multiplayer.multiplayer_peer = p
	return true

func stop() -> void:
	if active():
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	peer_to_name.clear()

# ============================================================ every frame

func _process(delta: float) -> void:
	if not active() or game.in_title:
		return
	send_timer += delta
	pos_timer += delta
	if pos_timer < 1.0 / 15.0:
		return
	pos_timer = 0.0
	# everyone: my position, about 15 times a second
	pos.rpc(game.me, game.player.position, game.player.facing, game.player.moving, game.current_home)
	if multiplayer.is_server() and peer_to_name.size() > 0:
		crowd.rpc(game.crowd_snapshot())
		if dirty and send_timer > 0.1 or send_timer > STATE_INTERVAL:
			send_timer = 0.0
			dirty = false
			push_state.rpc(game.gs.s)

# ============================================================ host side

func _on_peer_connected(_id: int) -> void:
	pass   # we wait for the partner's hello() to learn their name

func _on_peer_disconnected(id: int) -> void:
	if not multiplayer.is_server():
		return
	var pname: String = peer_to_name.get(id, "")
	peer_to_name.erase(id)
	if pname != "":
		game.player_left(pname)

## A partner introduces themselves. New names join with the trade they picked.
@rpc("any_peer", "call_remote", "reliable")
func hello(pname: String, trade: String) -> void:
	if not multiplayer.is_server():
		return
	var id := multiplayer.get_remote_sender_id()
	var s: Dictionary = game.gs.s
	pname = pname.strip_edges().left(16)
	if pname == "":
		pname = "Partner %d" % (peer_to_name.size() + 1)
	if peer_to_name.values().has(pname) or pname == game.me:
		refused.rpc_id(id, "Someone called %s is already in the store. Pick another name." % pname)
		return
	if not s["players"].has(pname) and s["players"].size() >= MAX_PLAYERS:
		refused.rpc_id(id, "This store already has %d partners." % MAX_PLAYERS)
		return
	peer_to_name[id] = pname
	game.player_joined(pname, trade)
	welcome.rpc_id(id, pname, game.gs.s)

## A partner pressed a button. Run it here, on the host.
@rpc("any_peer", "call_remote", "reliable")
func request(action: String, args: Dictionary) -> void:
	if not multiplayer.is_server():
		return
	var pname: String = peer_to_name.get(multiplayer.get_remote_sender_id(), "")
	if pname != "":
		game.perform(pname, action, args)

# ============================================================ partner side

func say_hello(pname: String, trade: String) -> void:
	hello.rpc_id(1, pname, trade)

func send_action(action: String, args: Dictionary) -> void:
	request.rpc_id(1, action, args)

@rpc("authority", "call_remote", "reliable")
func welcome(pname: String, state: Dictionary) -> void:
	game.joined_as(pname, state)

@rpc("authority", "call_remote", "reliable")
func refused(reason: String) -> void:
	game.leave_session(reason)

@rpc("authority", "call_remote", "reliable")
func push_state(state: Dictionary) -> void:
	game.receive_state(state)

@rpc("authority", "call_remote", "reliable")
func toast_to(msg: String, pname: String) -> void:
	if pname == "" or pname == game.me:
		game.toast(msg)

@rpc("authority", "call_remote", "reliable")
func morning(lines: Array, state: Dictionary) -> void:
	game.receive_state(state)
	game.wake_up(lines)

# ============================================================ everyone

@rpc("any_peer", "call_remote", "unreliable_ordered")
func pos(pname: String, p: Vector2, facing: Vector2i, moving: bool, home: String) -> void:
	game.move_remote(pname, p, facing, moving, home)

@rpc("authority", "call_remote", "unreliable_ordered")
func crowd(list: Array) -> void:
	game.show_crowd(list)
