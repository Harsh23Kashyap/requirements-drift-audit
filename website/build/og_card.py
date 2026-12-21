"""Draw public/share.png (1200 x 630) from public/data.json: the two regression fields on the ink panel.

Standard library only (zlib PNG writer), so it runs without a browser. Left field: unspecified cells;
right field: specified cells; a rose square is a cell whose pass rate fell by more than 20 points.
"""
import json
import os
import struct
import zlib

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W, H = 1200, 630
INK, QUIET, ROSE = (0x24, 0x20, 0x1B), (0x4A, 0x44, 0x3E), (0xF2, 0xAF, 0xC8)


def field(data, specified):
    """60 rows (requirements) by 60 columns (10 prompts of the type under each of 6 updates)."""
    grid = []
    for task in data["tasks"]:
        for r in range(20):
            row = []
            for u in range(6):
                for p in range(20):
                    if task["specified"][p][r] == specified:
                        row.append(task["diff"][u][p][r] < data["threshold"])
            grid.append(row)
    return grid


def main():
    data = json.load(open(os.path.join(SITE, "public", "data.json")))
    px = [[INK] * W for _ in range(H)]
    cell, gap = 7, 1
    size = 60 * (cell + gap) - gap
    top = (H - size) // 2
    for k, spec in enumerate((False, True)):
        left = (W - 2 * size - 96) // 2 + k * (size + 96)
        for gy, row in enumerate(field(data, spec)):
            for gx, hit in enumerate(row):
                colour = ROSE if hit else QUIET
                y0, x0 = top + gy * (cell + gap), left + gx * (cell + gap)
                for y in range(y0, y0 + cell):
                    line = px[y]
                    for x in range(x0, x0 + cell):
                        line[x] = colour
    raw = b"".join(b"\x00" + bytes(c for p in line for c in p) for line in px)
    chunk = lambda tag, body: struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(os.path.join(SITE, "public", "share.png"), "wb") as f:
        f.write(png)
    print("wrote public/share.png", len(png), "bytes")


if __name__ == "__main__":
    main()
