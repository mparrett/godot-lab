extends SceneTree

# One side of an ENet connection on loopback. The server sends a payload of
# --size bytes at --rate per second; the client stalls for --hitch-ms once per
# --hitch-every seconds, as a game does on a slow frame, and counts what arrives.
# Run headless: godot --headless --path . -s probe.gd -- --role=server

var role := "server"
var port := 27900
var size := 90000
var rate := 30.0
var seconds := 10.0
var drain := 3.0
var hitch_ms := 100
var hitch_every := 1.0
var reliable := false
var throttle := true

var peer := ENetMultiplayerPeer.new()
var connected_us := 0
var next_send_us := 0
var next_hitch_us := 0
var sent := 0
var received := 0
var bytes_received := 0
var last_seq := -1
var out_of_order := 0
var last_recv_us := 0
var max_gap_ms := 0.0
var hitches := 0
var enet_stats := {}
var finished := false


func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		var kv := arg.trim_prefix("--").split("=", true, 1)
		var value: String = kv[1] if kv.size() > 1 else "true"
		match kv[0]:
			"role":
				role = value
			"port":
				port = value.to_int()
			"size":
				size = value.to_int()
			"rate":
				rate = value.to_float()
			"seconds":
				seconds = value.to_float()
			"drain":
				drain = value.to_float()
			"hitch-ms":
				hitch_ms = value.to_int()
			"hitch-every":
				hitch_every = value.to_float()
			"reliable":
				reliable = value == "true"
			"throttle":
				throttle = value == "true"
	Engine.max_fps = 120
	if role == "server":
		peer.set_bind_ip("127.0.0.1")
	var err := peer.create_server(port, 1) if role == "server" else peer.create_client("127.0.0.1", port)
	if err != OK:
		_report({"error": "create failed: %d" % err})
		quit(2)
		return
	if role == "server":
		print("LISTENING %d" % port)
	peer.transfer_mode = MultiplayerPeer.TRANSFER_MODE_RELIABLE if reliable else MultiplayerPeer.TRANSFER_MODE_UNRELIABLE
	peer.peer_connected.connect(_on_connected)


func _on_connected(id: int) -> void:
	# ENet drops unreliable packets at the sender when it sees round-trip time
	# rise. A deceleration of 0 holds the throttle at full, so the only drops
	# left are the receiving socket's.
	if not throttle:
		var enet := peer.get_peer(id)
		if enet:
			enet.throttle_configure(5000, 2, 0)
	connected_us = Time.get_ticks_usec()
	next_send_us = connected_us
	next_hitch_us = connected_us + int(hitch_every * 1e6)


func _process(_delta: float) -> bool:
	if finished:
		return true
	peer.poll()
	var now := Time.get_ticks_usec()
	if connected_us == 0:
		if now > 15_000_000:
			_report({"error": "never connected"})
			quit(3)
		return false
	var elapsed := (now - connected_us) / 1e6
	if role == "server":
		if elapsed < seconds and now >= next_send_us:
			var payload := PackedByteArray()
			payload.resize(size)
			payload.encode_u32(0, sent)
			peer.put_packet(payload)
			sent += 1
			next_send_us += int(1e6 / rate)
	else:
		while peer.get_available_packet_count() > 0:
			var packet := peer.get_packet()
			var seq := packet.decode_u32(0)
			if seq < last_seq:
				out_of_order += 1
			last_seq = maxi(last_seq, seq)
			received += 1
			bytes_received += packet.size()
			if last_recv_us > 0:
				max_gap_ms = maxf(max_gap_ms, (now - last_recv_us) / 1000.0)
			last_recv_us = now
		if enet_stats.is_empty() and elapsed >= seconds:
			var enet := (peer as ENetMultiplayerPeer).get_peer(1)
			if enet:
				enet_stats = {
					"packet_loss": enet.get_statistic(ENetPacketPeer.PEER_PACKET_LOSS),
					"rtt_ms": enet.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME),
				}
		if elapsed < seconds and now >= next_hitch_us:
			OS.delay_msec(hitch_ms)
			hitches += 1
			next_hitch_us += int(hitch_every * 1e6)
	if elapsed >= seconds + drain:
		_finish()
	return false


func _finish() -> void:
	var result := {"role": role, "size": size, "reliable": reliable, "throttle": throttle}
	if role == "server":
		result["sent"] = sent
	else:
		result.merge({
			"received": received,
			"highest_seq": last_seq,
			"bytes_received": bytes_received,
			"out_of_order": out_of_order,
			"max_gap_ms": snappedf(max_gap_ms, 0.1),
			"hitches": hitches,
			"packet_loss": enet_stats.get("packet_loss", -1),
			"rtt_ms": enet_stats.get("rtt_ms", -1),
		})
	_report(result)
	finished = true
	peer.close()
	quit(0)


func _report(result: Dictionary) -> void:
	print("RESULT " + JSON.stringify(result))
