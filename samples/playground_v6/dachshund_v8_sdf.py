#!/usr/bin/env python3
"""
Stage 1 Offline 3D SDF Sculptor -> Exact Manifold Marching Tetrahedra (MT6) -> Taubin Smooth
v2.1 Articulation-Driven Topology Upgrade: Baby Dachshund Puppy (v8)
- Separating Interface: Slightly-parted neutral jaw/mouth (~8mm clear gap between upper lip
  and lower jaw) leading into a smooth carved interior oral cavity (100% watertight manifold,
  zero internal trapped shells).
- Separate manifold tongue (`dachshund_v8_tongue_hi.obj`) nestled inside the lower jaw.
"""
import time
import numpy as np

def smin_cubic(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - (h * h * h) * (k / 6.0)

def smax_cubic(a, b, k):
    return -smin_cubic(-a, -b, k)

def sd_sphere(x, y, z, cx, cy, cz, r):
    return np.sqrt((x - cx)**2 + (y - cy)**2 + (z - cz)**2) - r

def sd_ellipsoid(x, y, z, cx, cy, cz, rx, ry, rz):
    qx, qy, qz = x - cx, y - cy, z - cz
    k0 = np.sqrt((qx / rx)**2 + (qy / ry)**2 + (qz / rz)**2)
    k1 = np.sqrt((qx / (rx * rx))**2 + (qy / (ry * ry))**2 + (qz / (rz * rz))**2) + 1e-12
    return k0 * (k0 - 1.0) / k1

def sd_tapered_capsule(x, y, z, ax, ay, az, bx, by, bz, r1, r2):
    pax, pay, paz = x - ax, y - ay, z - az
    bax, bay, baz = bx - ax, by - ay, bz - az
    ba_dot = bax * bax + bay * bay + baz * baz + 1e-12
    h = np.clip((pax * bax + pay * bay + paz * baz) / ba_dot, 0.0, 1.0)
    dx = pax - bax * h
    dy = pay - bay * h
    dz = paz - baz * h
    r = r1 + (r2 - r1) * h
    return np.sqrt(dx * dx + dy * dy + dz * dz) - r

def eval_dachshund_v8_sdf(X, Y, Z):
    # Author facing -Y in forma Z-up so Front/ISO show the face directly
    Y = -Y
    ax = np.abs(X)

    # 1. Elongated plump baby dachshund "sausage" torso
    d_torso = sd_tapered_capsule(X, Y, Z, 0.0, 0.135, 0.148, 0.0, -0.185, 0.145, 0.095, 0.094)
    d_chest = sd_ellipsoid(X, Y, Z, 0.0, 0.165, 0.148, 0.088, 0.088, 0.082)
    d_rump = sd_ellipsoid(X, Y, Z, 0.0, -0.205, 0.148, 0.092, 0.085, 0.086)
    d_body = smin_cubic(smin_cubic(d_torso, d_chest, 0.042), d_rump, 0.042)

    # 2. Upward-sweeping long tapering tail
    d_t1 = sd_tapered_capsule(X, Y, Z, 0.0, -0.240, 0.160, 0.0, -0.335, 0.215, 0.032, 0.024)
    d_t2 = sd_tapered_capsule(X, Y, Z, 0.0, -0.335, 0.215, 0.0, -0.375, 0.300, 0.024, 0.013)
    d_body = smin_cubic(d_body, smin_cubic(d_t1, d_t2, 0.024), 0.028)

    # 3. Round puppy cranium + cheeks + UPPER muzzle (clearly above mouth split plane!)
    d_cran = sd_ellipsoid(X, Y, Z, 0.0, 0.175, 0.298, 0.114, 0.118, 0.106)
    d_cheek = sd_ellipsoid(ax, Y, Z, 0.060, 0.202, 0.262, 0.062, 0.064, 0.048)
    d_head = smin_cubic(d_cran, d_cheek, 0.040)

    # Upper snout/lip (lifted cleanly above z ~ 0.252)
    d_upper_snout = sd_tapered_capsule(X, Y, Z, 0.0, 0.235, 0.276, 0.0, 0.342, 0.268, 0.048, 0.032)
    d_head = smin_cubic(d_head, d_upper_snout, 0.028)

    # Cute rounded button nose at tip of upper snout
    d_nose = sd_ellipsoid(X, Y, Z, 0.0, 0.374, 0.274, 0.024, 0.019, 0.018)
    d_head = smin_cubic(d_head, d_nose, 0.008)

    # Articulated LOWER JAW (hinged near y=0.220, z=0.235, angled slightly open ~12 deg!)
    # Gives a clean 8-10mm bind-pose clearance gap from upper lip for CoR skinning!
    d_lower_jaw = sd_tapered_capsule(X, Y, Z, 0.0, 0.220, 0.226, 0.0, 0.326, 0.204, 0.042, 0.024)
    d_chin_pad = sd_ellipsoid(X, Y, Z, 0.0, 0.312, 0.202, 0.030, 0.032, 0.016)
    d_jaw = smin_cubic(d_lower_jaw, d_chin_pad, 0.012)
    # Connect jaw smoothly at the back hinge (under cheeks) with tight k so front lips stay separated
    d_head = smin_cubic(d_head, d_jaw, 0.016)

    # Carve clean exterior-connected ORAL CAVITY between upper snout and lower jaw!
    # Wedge extends out in front (y=0.395) so it opens cleanly to exterior (0 trapped shells)
    d_oral_front = sd_tapered_capsule(X, Y, Z, 0.0, 0.245, 0.244, 0.0, 0.388, 0.232, 0.032, 0.020)
    # Flatten oral cavity slightly vertically & widen in X so corners of mouth form a cute happy smile
    oz = 0.238 + (Z - 0.238) * 1.45
    ox = X * 0.72
    d_oral_slot = sd_tapered_capsule(ox, Y, oz, 0.0, 0.248, 0.244, 0.0, 0.395, 0.230, 0.029, 0.019)
    d_oral = smin_cubic(d_oral_front, d_oral_slot, 0.010)
    d_head = smax_cubic(d_head, -d_oral, 0.006)

    # Soft expressive brow puffs + orbital sockets
    d_brow = sd_ellipsoid(ax, Y, Z, 0.046, 0.260, 0.325, 0.030, 0.026, 0.019)
    d_head = smin_cubic(d_head, d_brow, 0.018)
    d_sock = sd_sphere(ax, Y, Z, 0.052, 0.280, 0.295, 0.023)
    d_head = smax_cubic(d_head, -d_sock, 0.008)

    # 4. Neck blend
    d_neck = sd_tapered_capsule(X, Y, Z, 0.0, 0.145, 0.180, 0.0, 0.168, 0.255, 0.084, 0.076)
    d = smin_cubic(d_body, d_neck, 0.038)
    d = smin_cubic(d, d_head, 0.038)

    # 5. Large velvety floppy ears
    d_ear_root = sd_tapered_capsule(ax, Y, Z, 0.078, 0.148, 0.340, 0.132, 0.158, 0.314, 0.036, 0.030)
    ex_ear = 0.142 + (ax - 0.142) * 1.85
    d_ear_drape = sd_tapered_capsule(ex_ear, Y, Z, 0.135, 0.158, 0.310, 0.150, 0.190, 0.165, 0.044, 0.056)
    d_ear_tip = sd_ellipsoid(ex_ear, Y, Z, 0.150, 0.194, 0.160, 0.042, 0.060, 0.052)
    d_ear = smin_cubic(smin_cubic(d_ear_root, d_ear_drape, 0.022), d_ear_tip, 0.022)
    d = smin_cubic(d, d_ear, 0.018)

    # 6. Short stubby puppy legs + chunky paws (grounded at z = 0)
    d_leg_f = sd_tapered_capsule(ax, Y, Z, 0.060, 0.140, 0.105, 0.064, 0.148, 0.026, 0.042, 0.034)
    d_paw_f = sd_ellipsoid(ax, Y, Z, 0.066, 0.172, 0.022, 0.040, 0.050, 0.025)
    d_leg_f = smin_cubic(d_leg_f, d_paw_f, 0.014)

    d_thigh_b = sd_ellipsoid(ax, Y, Z, 0.064, -0.165, 0.115, 0.048, 0.062, 0.055)
    d_leg_b = sd_tapered_capsule(ax, Y, Z, 0.062, -0.175, 0.095, 0.062, -0.168, 0.026, 0.040, 0.032)
    d_paw_b = sd_ellipsoid(ax, Y, Z, 0.064, -0.146, 0.022, 0.040, 0.050, 0.025)
    d_hind = smin_cubic(smin_cubic(d_thigh_b, d_leg_b, 0.022), d_paw_b, 0.014)

    d = smin_cubic(d, d_leg_f, 0.028)
    d = smin_cubic(d, d_hind, 0.030)

    # 7. Flat ground cut at z = 0
    d = smax_cubic(d, -Z, 0.004)
    return d

def eval_tongue_sdf(X, Y, Z):
    # Cute rounded pink puppy tongue nestled cleanly inside lower jaw, peeking slightly at tip
    Y = -Y
    tz = 0.220 + (Z - 0.220) * 2.1
    d1 = sd_tapered_capsule(X, Y, tz, 0.0, 0.255, 0.226, 0.0, 0.336, 0.214, 0.022, 0.018)
    d2 = sd_ellipsoid(X, Y, tz, 0.0, 0.340, 0.212, 0.019, 0.018, 0.012)
    return smin_cubic(d1, d2, 0.008)

# --- Exact 100% Watertight Manifold Marching Tetrahedra (MT6) ---
TET6 = np.array([
    [0, 5, 1, 7], [0, 1, 3, 7], [0, 3, 2, 7],
    [0, 2, 6, 7], [0, 6, 4, 7], [0, 4, 5, 7],
], dtype=np.int32)
CORNER_OFFSETS = np.array([
    [0,0,0], [1,0,0], [0,1,0], [1,1,0],
    [0,0,1], [1,0,1], [0,1,1], [1,1,1]
], dtype=np.int32)

def _build_mt_table():
    P = np.array([[0.,0.,0.], [1.,0.,0.], [0.,1.,0.], [0.,0.,1.]])
    table = []
    for mask in range(16):
        inside = [i for i in range(4) if (mask >> i) & 1]
        outside = [i for i in range(4) if not ((mask >> i) & 1)]
        if len(inside) in (0, 4):
            table.append([]); continue
        if len(inside) == 1:
            i0 = inside[0]; o0, o1, o2 = outside
            edges = [(i0, o0), (i0, o1), (i0, o2)]
            pts = [0.5*(P[a]+P[b]) for a,b in edges]
            if np.dot(np.cross(pts[1]-pts[0], pts[2]-pts[0]), (P[o0]+P[o1]+P[o2])/3.0 - P[i0]) < 0:
                edges = [edges[0], edges[2], edges[1]]
            table.append([edges])
        elif len(inside) == 3:
            o0 = outside[0]; i0, i1, i2 = inside
            edges = [(i0, o0), (i1, o0), (i2, o0)]
            pts = [0.5*(P[a]+P[b]) for a,b in edges]
            if np.dot(np.cross(pts[1]-pts[0], pts[2]-pts[0]), P[o0] - (P[i0]+P[i1]+P[i2])/3.0) < 0:
                edges = [edges[0], edges[2], edges[1]]
            table.append([edges])
        else:
            i0, i1 = inside; o0, o1 = outside
            q = [(i0, o0), (i0, o1), (i1, o1), (i1, o0)]
            pts = [0.5*(P[a]+P[b]) for a,b in q]
            if np.dot(np.cross(pts[1]-pts[0], pts[2]-pts[0]), 0.5*(P[o0]+P[o1]) - 0.5*(P[i0]+P[i1])) < 0:
                q = [q[0], q[3], q[2], q[1]]
            table.append([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
    return table

MT_TABLE = _build_mt_table()

def extract_mt6(val, xs, ys, zs):
    nx, ny, nz = val.shape
    inside = val <= 0.0
    c_in = np.stack([
        inside[:-1,:-1,:-1], inside[1:,:-1,:-1], inside[:-1,1:,:-1], inside[1:,1:,:-1],
        inside[:-1,:-1,1:],  inside[1:,:-1,1:],  inside[:-1,1:,1:],  inside[1:,1:,1:],
    ], axis=-1)
    any_in = c_in.any(axis=-1)
    all_in = c_in.all(axis=-1)
    ix, iy, iz = np.where(any_in & ~all_in)
    edge_map = {}
    verts = []
    tris = []
    def get_v(p0, p1):
        key = (p0, p1) if p0 < p1 else (p1, p0)
        vid = edge_map.get(key)
        if vid is not None: return vid
        v0 = val[p0]; v1 = val[p1]
        t = float(np.clip(-v0 / (v1 - v0 + 1e-12), 0.01, 0.99))
        px = xs[p0[0]] + t * (xs[p1[0]] - xs[p0[0]])
        py = ys[p0[1]] + t * (ys[p1[1]] - ys[p0[1]])
        pz = zs[p0[2]] + t * (zs[p1[2]] - zs[p0[2]])
        vid = len(verts); verts.append((px, py, pz)); edge_map[key] = vid
        return vid
    for cx, cy, cz in zip(ix.tolist(), iy.tolist(), iz.tolist()):
        pts = [(cx+int(o[0]), cy+int(o[1]), cz+int(o[2])) for o in CORNER_OFFSETS]
        ins = [bool(inside[p]) for p in pts]
        for tet in TET6:
            mask = (1 if ins[tet[0]] else 0) | (2 if ins[tet[1]] else 0) | (4 if ins[tet[2]] else 0) | (8 if ins[tet[3]] else 0)
            for tri in MT_TABLE[mask]:
                v0 = get_v(pts[tet[tri[0][0]]], pts[tet[tri[0][1]]])
                v1 = get_v(pts[tet[tri[1][0]]], pts[tet[tri[1][1]]])
                v2 = get_v(pts[tet[tri[2][0]]], pts[tet[tri[2][1]]])
                if v0 != v1 and v1 != v2 and v2 != v0:
                    tris.append((v0, v1, v2))
    return np.array(verts, dtype=np.float64), np.array(tris, dtype=np.int32)

def taubin_smooth(verts, tris, iters=5, lam=0.45, mu=-0.48):
    v = verts.copy(); n = len(v)
    a, b, c = tris[:,0], tris[:,1], tris[:,2]
    src = np.concatenate([a, b, b, c, c, a])
    dst = np.concatenate([b, a, c, b, a, c])
    deg = np.bincount(src, minlength=n).astype(np.float64)
    deg[deg == 0] = 1.0
    for _ in range(iters):
        for w in (lam, mu):
            acc = np.zeros_like(v)
            np.add.at(acc, src, v[dst])
            avg = acc / deg[:, None]
            v = v + w * (avg - v)
    return v

def write_obj(path, verts, tris, name="mesh"):
    with open(path, 'w') as f:
        f.write(f"o {name}\n")
        for x, y, z in verts:
            f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
        for a, b, c in tris:
            f.write(f"f {a+1} {b+1} {c+1}\n")

def build_part(sdf_fn, bounds, step, smooth_iters, out_path, name):
    t0 = time.time()
    xs = np.arange(bounds[0][0], bounds[0][1] + step, step)
    ys = np.arange(bounds[1][0], bounds[1][1] + step, step)
    zs = np.arange(bounds[2][0], bounds[2][1] + step, step)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    val = sdf_fn(X, Y, Z)
    verts, tris = extract_mt6(val, xs, ys, zs)
    verts = taubin_smooth(verts, tris, iters=smooth_iters)
    if name == "dachshund_v8":
        verts[:, 2] -= verts[:, 2].min()
    write_obj(out_path, verts, tris, name)
    print(f"[{name}] V={len(verts)} F={len(tris)} in {time.time()-t0:.2f}s -> {out_path}")

if __name__ == "__main__":
    build_part(
        eval_dachshund_v8_sdf,
        [(-0.21, 0.21), (-0.43, 0.43), (-0.02, 0.44)],
        step=0.0058, smooth_iters=5,
        out_path="dachshund_v8_hi.obj", name="dachshund_v8"
    )
    build_part(
        eval_tongue_sdf,
        [(-0.05, 0.05), (-0.38, -0.22), (0.18, 0.26)],
        step=0.0030, smooth_iters=4,
        out_path="dachshund_v8_tongue_hi.obj", name="dachshund_tongue"
    )
