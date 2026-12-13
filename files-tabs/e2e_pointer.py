"""Virtual mouse for e2e.sh: reads "x y" lines and left-clicks there (1100x900 output).

Speaks just enough Wayland for wlr-virtual-pointer. It stays connected, because a window only gets
pointer events while the seat has a pointer.
"""
import os
import socket
import struct
import sys
import time

WIDTH, HEIGHT = 1100, 900
BUTTON_LEFT = 0x110
MANAGER = "zwlr_virtual_pointer_manager_v1"
REGISTRY, CALLBACK, MANAGER_ID, POINTER = 2, 3, 4, 5

sock = socket.socket(socket.AF_UNIX)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))


def request(obj, opcode, body=b""):
    sock.sendall(struct.pack("<II", obj, (8 + len(body)) << 16 | opcode) + body)


def string(text):
    data = text.encode() + b"\0"
    return struct.pack("<I", len(data)) + data + b"\0" * (-len(data) % 4)


def find_manager():
    """The registry name of the virtual pointer manager."""
    request(1, 1, struct.pack("<I", REGISTRY))
    request(1, 0, struct.pack("<I", CALLBACK))
    data, found = b"", {}
    while True:
        data += sock.recv(65536)
        while len(data) >= 8:
            obj, word = struct.unpack("<II", data[:8])
            size = word >> 16
            if len(data) < size:
                break
            body, data = data[8:size], data[size:]
            if obj == REGISTRY and word & 0xFFFF == 0:
                name, length = struct.unpack("<II", body[:8])
                found[body[8 : 8 + length - 1].decode()] = name
            elif obj == CALLBACK:
                return found[MANAGER]


def now():
    return int(time.monotonic() * 1000) & 0xFFFFFFFF


def frame():
    request(POINTER, 4)
    time.sleep(0.06)


request(REGISTRY, 0, struct.pack("<I", find_manager()) + string(MANAGER) + struct.pack("<II", 1, MANAGER_ID))
request(MANAGER_ID, 0, struct.pack("<II", 0, POINTER))
for line in iter(sys.stdin.readline, ""):
    x, y = map(int, line.split())
    for offset in (3, 0):  # a real movement, so the window notices the new position
        request(POINTER, 1, struct.pack("<IIIII", now(), x - offset, y, WIDTH, HEIGHT))
        frame()
    for pressed in (1, 0):
        request(POINTER, 2, struct.pack("<III", now(), BUTTON_LEFT, pressed))
        frame()
