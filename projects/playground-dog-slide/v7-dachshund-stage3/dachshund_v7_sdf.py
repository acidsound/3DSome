#!/usr/bin/env python3
"""
Stage 1 Offline 3D SDF Sculptor -> Exact Manifold Marching Tetrahedra (MT6) -> Taubin Smooth
Original Design Brief: Baby Dachshund Puppy (v7)
- Primary (70%): Elongated plump baby sausage torso, big round puppy head with soft tapered
  dachshund muzzle, large velvety floppy ears draping from upper crown down past the cheeks,
  comically short stubby puppy legs with chunky paws grounded flush at z = 0.
- Secondary (20%): Cheerful upward-sweeping long tapering dachshund tail, clean closed happy
  muzzle + rounded button nose, gentle orbital eye sockets for separate rigid eyeballs.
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

def eval_dachshund_sdf(X, Y, Z):
    # Author facing -Y so Forma Front (F) and ISO views show the face directly
    Y = -Y
    ax = np.abs(X)

    # 1. Elongated plump baby dachshund "sausage" torso (low to the ground!)
    # Chest at y=+0.135, rump at y=-0.185 -> unmistakable long low dachshund silhouette
    d_torso = sd_tapered_capsule(X, Y, Z, 0.0, 0.135, 0.148, 0.0, -0.185, 0.145, 0.095, 0.094)
    # Soft baby chest keel in front
    d_chest = sd_ellipsoid(X, Y, Z, 0.0, 0.165, 0.148, 0.088, 0.088, 0.082)
    # Rounded baby rump
    d_rump = sd_ellipsoid(X, Y, Z, 0.0, -0.205, 0.148, 0.092, 0.085, 0.086)
    d_body = smin_cubic(smin_cubic(d_torso, d_chest, 0.042), d_rump, 0.042)

    # 2. Classic cheerful long tapering dachshund tail (sweeping smoothly up behind rump)
    d_t1 = sd_tapered_capsule(X, Y, Z, 0.0, -0.240, 0.160, 0.0, -0.335, 0.215, 0.032, 0.024)
    d_t2 = sd_tapered_capsule(X, Y, Z, 0.0, -0.335, 0.215, 0.0, -0.375, 0.300, 0.024, 0.013)
    d_tail = smin_cubic(d_t1, d_t2, 0.024)
    d_body = smin_cubic(d_body, d_tail, 0.028)

    # 3. Big round expressive baby dachshund head + soft elongated puppy muzzle
    d_cran = sd_ellipsoid(X, Y, Z, 0.0, 0.175, 0.295, 0.114, 0.118, 0.108)
    # Soft baby cheeks
    d_cheek = sd_ellipsoid(ax, Y, Z, 0.056, 0.205, 0.258, 0.066, 0.068, 0.052)
    d_head = smin_cubic(d_cran, d_cheek, 0.045)

    # Classic dachshund tapered rounded snout (proportionately cute for a baby puppy)
    d_snout = sd_tapered_capsule(X, Y, Z, 0.0, 0.235, 0.264, 0.0, 0.338, 0.252, 0.054, 0.036)
    d_head = smin_cubic(d_head, d_snout, 0.032)

    # Soft closed lower jaw / chin (friendly baby smile)
    d_chin = sd_ellipsoid(X, Y, Z, 0.0, 0.285, 0.228, 0.040, 0.058, 0.024)
    d_head = smin_cubic(d_head, d_chin, 0.018)

    # Clean surface-only gentle smile crease (positioned outside snout surface so zero internal tunnel bubbles!)
    d_smile = sd_tapered_capsule(ax, Y, Z, 0.0, 0.352, 0.234, 0.048, 0.296, 0.246, 0.009, 0.008)
    d_head = smax_cubic(d_head, -d_smile, 0.006)

    # Cute rounded puppy nose button at tip of snout
    d_nose = sd_ellipsoid(X, Y, Z, 0.0, 0.372, 0.262, 0.025, 0.020, 0.019)
    d_head = smin_cubic(d_head, d_nose, 0.008)

    # Soft expressive baby brow puffs above eyes
    d_brow = sd_ellipsoid(ax, Y, Z, 0.046, 0.260, 0.322, 0.030, 0.026, 0.019)
    d_head = smin_cubic(d_head, d_brow, 0.018)

    # Gentle orbital eye sockets for separate glossy rigid eyeballs
    d_sock = sd_sphere(ax, Y, Z, 0.052, 0.280, 0.292, 0.023)
    d_head = smax_cubic(d_head, -d_sock, 0.008)

    # 4. Blend head smoothly into body via plump puppy neck
    d_neck = sd_tapered_capsule(X, Y, Z, 0.0, 0.145, 0.180, 0.0, 0.168, 0.255, 0.084, 0.078)
    d = smin_cubic(d_body, d_neck, 0.038)
    d = smin_cubic(d, d_head, 0.042)

    # 5. SIGNATURE LARGE VELVETY FLOPPY DACHSHUND EARS!
    # Root anchored deep into upper side of cranium (0.082, 0.145, 0.335),
    # arching smoothly outward over the temple and draping long & softly down past the jaw!
    # Slightly flattened side-to-side (X) like real velvety dachshund ear leather.
    d_ear_root = sd_tapered_capsule(
        ax, Y, Z,
        0.078, 0.148, 0.338,   # deep inside upper-side cranium
        0.132, 0.158, 0.312,   # soft fold over the temple
        0.036, 0.030
    )
    # Upper drape hanging downward cleanly outside the cheek (x ~ 0.138 -> 0.148)
    # Flatten locally in X around x=0.142 so the ear has realistic soft velvet thickness
    ex_ear = 0.142 + (ax - 0.142) * 1.85
    d_ear_drape = sd_tapered_capsule(
        ex_ear, Y, Z,
        0.135, 0.158, 0.308,
        0.150, 0.190, 0.165,   # long velvety ear hanging down to chest level!
        0.044, 0.056           # gently widens into classic rounded dachshund ear lobe!
    )
    d_ear_tip = sd_ellipsoid(ex_ear, Y, Z, 0.150, 0.194, 0.160, 0.042, 0.060, 0.052)
    d_ear = smin_cubic(smin_cubic(d_ear_root, d_ear_drape, 0.022), d_ear_tip, 0.022)
    # Blend ONLY the upper root smoothly into the cranium (tight k=0.018 so lower ear stays cleanly free!)
    d = smin_cubic(d, d_ear, 0.018)

    # 6. Comically short stubby baby dachshund legs + oversized cute puppy paws (grounded at z = 0)
    d_leg_f = sd_tapered_capsule(ax, Y, Z, 0.060, 0.140, 0.105, 0.064, 0.148, 0.026, 0.042, 0.034)
    d_paw_f = sd_ellipsoid(ax, Y, Z, 0.066, 0.172, 0.022, 0.040, 0.050, 0.025)
    d_leg_f = smin_cubic(d_leg_f, d_paw_f, 0.014)

    d_thigh_b = sd_ellipsoid(ax, Y, Z, 0.064, -0.165, 0.115, 0.048, 0.062, 0.055)
    d_leg_b = sd_tapered_capsule(ax, Y, Z, 0.062, -0.175, 0.095, 0.062, -0.168, 0.026, 0.040, 0.032)
    d_paw_b = sd_ellipsoid(ax, Y, Z, 0.064, -0.146, 0.022, 0.040, 0.050, 0.025)
    d_hind = smin_cubic(smin_cubic(d_thigh_b, d_leg_b, 0.022), d_paw_b, 0.014)

    d = smin_cubic(d, d_leg_f, 0.028)
    d = smin_cubic(d, d_hind, 0.030)

    # 7. Flat ground plane cut at z = 0.0 with gentle bottom fillet
    d = smax_cubic(d, -Z, 0.004)
    return d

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

def marching_tetrahedra(F, xs, ys, zs):
    nx, ny, nz = F.shape
    neg = F < 0.0
    c = [neg[dx:nx-1+dx, dy:ny-1+dy, dz:nz-1+dz] for dx, dy, dz in CORNER_OFFSETS]
    s = sum(ci.astype(np.uint8) for ci in c)
    ai, aj, ak = np.nonzero((s > 0) & (s < 8))
    stride_y = nz; stride_x = ny * nz
    M = len(ai)
    vals = np.empty((M, 8), dtype=np.float64)
    gids = np.empty((M, 8), dtype=np.int64)
    for ci, (dx, dy, dz) in enumerate(CORNER_OFFSETS):
        vals[:, ci] = F[ai + dx, aj + dy, ak + dz]
        gids[:, ci] = (ai + dx) * stride_x + (aj + dy) * stride_y + (ak + dz)
    in_c = vals < 0.0
    tri_edges_u, tri_edges_v = [], []
    for t in TET6:
        t_in = in_c[:, t]
        mask = (t_in[:,0].astype(np.int32) | (t_in[:,1].astype(np.int32)<<1)
                | (t_in[:,2].astype(np.int32)<<2) | (t_in[:,3].astype(np.int32)<<3))
        for m in range(1, 15):
            idx = np.nonzero(mask == m)[0]
            if len(idx) == 0: continue
            for tri in MT_TABLE[m]:
                us, vs = [], []
                for a, b in tri:
                    ga = gids[idx, t[a]]; gb = gids[idx, t[b]]
                    us.append(np.minimum(ga, gb)); vs.append(np.maximum(ga, gb))
                tri_edges_u.append(np.stack(us, axis=1).reshape(-1))
                tri_edges_v.append(np.stack(vs, axis=1).reshape(-1))
    eu = np.concatenate(tri_edges_u); ev = np.concatenate(tri_edges_v)
    keys = np.empty(len(eu), dtype=[("u", np.int64), ("v", np.int64)])
    keys["u"] = eu; keys["v"] = ev
    uniq, inv = np.unique(keys, return_inverse=True)
    u_id = uniq["u"]; v_id = uniq["v"]
    ui = u_id // stride_x; rem = u_id % stride_x; uj = rem // stride_y; uk = rem % stride_y
    vi = v_id // stride_x; rem = v_id % stride_x; vj = rem // stride_y; vk = rem % stride_y
    fu = F[ui, uj, uk]; fv = F[vi, vj, vk]
    t_interp = np.clip(fu / (fu - fv + 1e-12), 1e-4, 1.0 - 1e-4)
    verts = np.empty((len(uniq), 3), dtype=np.float64)
    verts[:, 0] = xs[ui] + t_interp * (xs[vi] - xs[ui])
    verts[:, 1] = ys[uj] + t_interp * (ys[vj] - ys[uj])
    verts[:, 2] = zs[uk] + t_interp * (zs[vk] - zs[uk])
    return verts, inv.reshape(-1, 3).astype(np.int32)

def taubin_smooth(verts, tris, iters=6, lam=0.45, mu=-0.48):
    n = len(verts)
    e0 = np.concatenate([tris[:,0], tris[:,1], tris[:,2]])
    e1 = np.concatenate([tris[:,1], tris[:,2], tris[:,0]])
    deg = np.maximum(np.bincount(e0, minlength=n).astype(np.float64), 1.0)
    v = verts.copy()
    for _ in range(iters):
        for w in (lam, mu):
            acc = np.zeros_like(v)
            np.add.at(acc, e0, v[e1])
            v = v + w * (acc / deg[:, None] - v)
            v[:, 2] = np.maximum(v[:, 2], 0.0)
    return v

def write_obj(path, verts, tris):
    with open(path, "w") as f:
        for x, y, z in verts:
            f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
        for a, b, c in tris:
            f.write(f"f {a+1} {b+1} {c+1}\n")

def main():
    t0 = time.time()
    nx, ny, nz = 78, 126, 86
    xs = np.linspace(-0.22, 0.22, nx)
    ys = np.linspace(-0.41, 0.42, ny)
    zs = np.linspace(-0.03, 0.44, nz)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    F = eval_dachshund_sdf(X, Y, Z)
    verts, tris = marching_tetrahedra(F, xs, ys, zs)
    verts = taubin_smooth(verts, tris, iters=6)
    verts[:, 2] -= verts[:, 2].min()
    out_path = "/home/spark/wrong-stack/samples/playground_v4/dachshund_v7_hi.obj"
    write_obj(out_path, verts, tris)
    print(f"Built dachshund_v7_hi.obj in {time.time()-t0:.2f}s: V={len(verts)} F={len(tris)} z=[{verts[:,2].min():.5f}, {verts[:,2].max():.5f}]")

if __name__ == "__main__":
    main()
