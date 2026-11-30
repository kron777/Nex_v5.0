@app.get("/api/chat/recent")
def api_chat_recent():
    """Return chat messages newer than ?since= unix timestamp.
    Used by the GUI to pick up messages Nex writes on her own initiative
    (e.g. from focus_loop's stuck-ping mechanism)."""
    reader = state.readers.get("conversations")
    if reader is None:
        return jsonify({"messages": []}), 503
    try:
        since = float(request.args.get("since", 0))
    except ValueError:
        since = 0
    try:
        rows = reader.read(
            "SELECT id, session_id, role, content, register, timestamp "
            "FROM messages WHERE timestamp > ? "
            "ORDER BY timestamp DESC LIMIT 50",
            (int(since),)
        )
        return jsonify({
            "messages": [
                {
                    "id": r["id"],
                    "session_id": r["session_id"],
                    "role": r["role"],
                    "content": r["content"],
                    "register": r["register"],
                    "timestamp": r["timestamp"],
                }
                for r in rows
            ]
        })
    except Exception as e:
        error_channel.record(
            f"chat recent read failed: {e}",
            source="gui.server", exc=e
        )
        return jsonify({"error": str(e)}), 500

