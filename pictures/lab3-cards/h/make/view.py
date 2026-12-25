"""The seat: one camera for the scene, the print and the words. Centimetres; x right, y away from you, z up; screen in points."""
import math
class View:
    def __init__(s, h=50, back=10, pitch=58, f=700, cy=422, w=390, H=844): s.h, s.b, s.p, s.f, s.cy, s.w, s.H = h, back, math.radians(pitch), f, cy, w, H
    def __call__(s, x, y, z=0.0):
        dy, dz = y + s.b, z - s.h; c, n = math.cos(s.p), math.sin(s.p); d = dy * c - dz * n
        return s.w / 2 + s.f * x / d, s.cy - s.f * (dy * n + dz * c) / d
    def scale(s, x, y, z=0.0): dy, dz = y + s.b, z - s.h; return s.f / (dy * math.cos(s.p) - dz * math.sin(s.p))
    def ground(s, X, Y, z=0.0):
        """the point of the table under a point of the screen"""
        a, u = (X - s.w / 2) / s.f, (s.cy - Y) / s.f; c, n = math.cos(s.p), math.sin(s.p)
        dy, dz = c + u * n, -n + u * c; k = (z - s.h) / dz
        return a * k, dy * k - s.b
