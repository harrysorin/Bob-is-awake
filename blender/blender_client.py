"""
Blender MCP client — protocol: null-byte-delimited JSON over TCP.
Usage:  from blender.blender_client import blender_exec, blender_query
"""
import socket
import json

HOST = "127.0.0.1"
PORT = 9876
TIMEOUT = 20


def blender_exec(code: str, strict_json: bool = True) -> dict:
    """Send Python code to Blender and return the response dict."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    sock.connect((HOST, PORT))
    payload = json.dumps({"type": "execute", "code": code, "strict_json": strict_json}) + "\x00"
    sock.sendall(payload.encode("utf-8"))
    buf = bytearray()
    while True:
        chunk = sock.recv(4096)
        if not chunk:
            break
        buf += chunk
        if b"\x00" in buf:
            break
    sock.close()
    return json.loads(buf.rstrip(b"\x00"))


def blender_query(expr: str) -> object:
    """Evaluate a Python expression in Blender and return the result value."""
    code = f"result = {expr}"
    r = blender_exec(code, strict_json=True)
    if r.get("status") != "ok":
        raise RuntimeError(r.get("message", r))
    return r["result"]


if __name__ == "__main__":
    # quick smoke-test
    r = blender_query("[o.name for o in __import__('bpy').context.scene.objects]")
    print("Scene objects:", r)
