#!/usr/bin/env python3
"""
Stage 2 Cycle 2 Offline 3D SDF Organic Sculptor -> Watertight Surface Nets Mesher
Refinements:
- Inner-ear concavity aligned cleanly inside the front face of each upright ear (uniform rim, zero forehead dimple)
- Compact tucked happy smile + tongue + distinct sculpted chest ruff + 3-toe paw grooves
- Facing -Y so Forma's Front (F) and ISO views display the character's face directly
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

def eval_dog_sdf(X, Y, Z):
    # Author in canonical +Y facing coordinates; we will rotate cleanly on export or evaluate at -Y
    Y = -Y  # Face -Y so Forma's Front (F) and ISO camera show the face!
    ax = np.abs(X)

    # 1. Head: soft pear-shaped kawaii silhouette (wide plush cheeks + gentle cranium)
    d_cran = sd_ellipsoid(X, Y, Z, 0.0, 0.085, 0.375, 0.132, 0.128, 0.130)
    d_cheek = sd_ellipsoid(ax, Y, Z, 0.068, 0.122, 0.318, 0.088, 0.084, 0.068)
    d_head = smin_cubic(d_cran, d_cheek, 0.052)

    # Cute short snout + twin rounded upper lip cushions
    d_muzzle = sd_ellipsoid(X, Y, Z, 0.0, 0.188, 0.326, 0.060, 0.058, 0.046)
    d_head = smin_cubic(d_head, d_muzzle, 0.030)

    d_lip = sd_ellipsoid(ax, Y, Z, 0.025, 0.215, 0.314, 0.031, 0.027, 0.021)
    d_head = smin_cubic(d_head, d_lip, 0.015)

    # Soft brow fullness above eye sockets
    d_brow = sd_ellipsoid(ax, Y, Z, 0.054, 0.184, 0.398, 0.036, 0.032, 0.024)
    d_head = smin_cubic(d_head, d_brow, 0.022)

    # Upright pointed-round ears deeply embedded into upper cranium
    ey = 0.072 + (Y - 0.072) * 1.45
    d_ear_outer = sd_tapered_capsule(ax, ey, Z, 0.072, 0.072, 0.435, 0.105, 0.072, 0.568, 0.056, 0.018)
    d_head = smin_cubic(d_head, d_ear_outer, 0.028)

    # Inner-ear concavity aligned strictly on the front face of the ear (y=0.090..0.084, z=0.468..0.542)
    d_ear_inner = sd_tapered_capsule(ax, Y, Z, 0.084, 0.092, 0.472, 0.102, 0.086, 0.544, 0.028, 0.008)
    d_head = smax_cubic(d_head, -d_ear_inner, 0.008)

    # Smiling open mouth cavity tucked cleanly under upper lips
    d_mouth_cut = sd_ellipsoid(X, Y, Z, 0.0, 0.200, 0.282, 0.050, 0.042, 0.026)
    d_head = smax_cubic(d_head, -d_mouth_cut, 0.009)

    # Compact cute tongue emerging gently from the mouth cavity
    d_tongue = sd_tapered_capsule(X, Y, Z, 0.0, 0.186, 0.278, 0.0, 0.208, 0.252, 0.015, 0.016)
    d_tongue_groove = sd_tapered_capsule(X, Y, Z, 0.0, 0.204, 0.282, 0.0, 0.222, 0.256, 0.0045, 0.0045)
    d_tongue = smax_cubic(d_tongue, -d_tongue_groove, 0.003)
    d_head = smin_cubic(d_head, d_tongue, 0.005)

    # Soft rounded nose button seated on snout tip
    d_nose = sd_ellipsoid(X, Y, Z, 0.0, 0.236, 0.338, 0.026, 0.019, 0.018)
    d_head = smin_cubic(d_head, d_nose, 0.007)

    # Gentle orbital eye sockets for separate rigid eyeballs
    d_sock = sd_sphere(ax, Y, Z, 0.056, 0.204, 0.365, 0.025)
    d_head = smax_cubic(d_head, -d_sock, 0.009)

    # 2. Compact puppy torso + smooth neck transition
    d_torso = sd_tapered_capsule(X, Y, Z, 0.0, 0.068, 0.188, 0.0, -0.095, 0.175, 0.110, 0.106)
    d_neck = sd_tapered_capsule(X, Y, Z, 0.0, 0.072, 0.215, 0.0, 0.088, 0.315, 0.095, 0.088)
    d_body = smin_cubic(d_torso, d_neck, 0.040)
    d = smin_cubic(d_head, d_body, 0.045)

    # 3. Sculpted fluffy chest ruff (3 crisp yet soft downward fur tufts on front chest)
    d_ruff_c = sd_tapered_capsule(X, Y, Z, 0.0, 0.140, 0.255, 0.0, 0.162, 0.138, 0.050, 0.011)
    d_ruff_s = sd_tapered_capsule(ax, Y, Z, 0.056, 0.122, 0.262, 0.060, 0.140, 0.165, 0.040, 0.009)
    d_ruff = smin_cubic(d_ruff_c, d_ruff_s, 0.014)
    d = smin_cubic(d, d_ruff, 0.014)

    # 4. Chunky tapered legs + rounded paws + 3 sculpted toe grooves
    d_leg_f = sd_tapered_capsule(ax, Y, Z, 0.062, 0.074, 0.185, 0.062, 0.080, 0.032, 0.048, 0.038)
    d_paw_f = sd_ellipsoid(ax, Y, Z, 0.062, 0.095, 0.025, 0.042, 0.050, 0.028)
    d_leg_f = smin_cubic(d_leg_f, d_paw_f, 0.015)

    d_leg_b = sd_tapered_capsule(ax, Y, Z, 0.066, -0.095, 0.175, 0.066, -0.092, 0.032, 0.052, 0.038)
    d_paw_b = sd_ellipsoid(ax, Y, Z, 0.066, -0.075, 0.025, 0.042, 0.050, 0.028)
    d_leg_b = smin_cubic(d_leg_b, d_paw_b, 0.015)

    d = smin_cubic(d, d_leg_f, 0.036)
    d = smin_cubic(d, d_leg_b, 0.038)

    for gx in (-0.014, 0.014):
        g_f = sd_tapered_capsule(ax, Y, Z, 0.062 + gx, 0.145, 0.002, 0.062 + gx, 0.132, 0.034, 0.0055, 0.004)
        g_b = sd_tapered_capsule(ax, Y, Z, 0.066 + gx, -0.025, 0.002, 0.066 + gx, -0.038, 0.034, 0.0055, 0.004)
        d = smax_cubic(d, -g_f, 0.004)
        d = smax_cubic(d, -g_b, 0.004)

    # 5. Fluffy curled husky tail arching up behind the rump
    d_t1 = sd_tapered_capsule(X, Y, Z, 0.0, -0.155, 0.190, 0.0, -0.228, 0.250, 0.036, 0.054)
    d_t2 = sd_tapered_capsule(X, Y, Z, 0.0, -0.228, 0.250, 0.0, -0.215, 0.340, 0.054, 0.044)
    d_t3 = sd_tapered_capsule(X, Y, Z, 0.0, -0.215, 0.340, 0.0, -0.165, 0.365, 0.044, 0.022)
    d_tail = smin_cubic(smin_cubic(d_t1, d_t2, 0.028), d_t3, 0.024)
    d = smin_cubic(d, d_tail, 0.028)

    # 6. Flat ground plane cut at z = 0.0 with gentle bottom fillet
    d = smax_cubic(d, -Z, 0.004)
    return d

def surface_nets(F, xs, ys, zs):
    nx, ny, nz = F.shape
    neg = F < 0.0
    c000 = neg[:-1, :-1, :-1]; c100 = neg[1:, :-1, :-1]
    c010 = neg[:-1, 1:, :-1];  c110 = neg[1:, 1:, :-1]
    c001 = neg[:-1, :-1, 1:];  c101 = neg[1:, :-1, 1:]
    c011 = neg[:-1, 1:, 1:];   c111 = neg[1:, 1:, 1:]
    s = (c000.astype(np.uint8) + c100 + c010 + c110 + c001 + c101 + c011 + c111)
    active = (s > 0) & (s < 8)
    ai, aj, ak = np.nonzero(active)
    vidx = np.full((nx - 1, ny - 1, nz - 1), -1, dtype=np.int32)
    vidx[ai, aj, ak] = np.arange(len(ai), dtype=np.int32)
    verts = np.zeros((len(ai), 3), dtype=np.float64)
    counts = np.zeros(len(ai), dtype=np.float64)
    edges_local = [
        ((0,0,0),(1,0,0)),((0,1,0),(1,1,0)),((0,0,1),(1,0,1)),((0,1,1),(1,1,1)),
        ((0,0,0),(0,1,0)),((1,0,0),(1,1,0)),((0,0,1),(0,1,1)),((1,0,1),(1,1,1)),
        ((0,0,0),(0,0,1)),((1,0,0),(1,0,1)),((0,1,0),(0,1,1)),((1,1,0),(1,1,1)),
    ]
    for (dx0, dy0, dz0), (dx1, dy1, dz1) in edges_local:
        f0 = F[ai + dx0, aj + dy0, ak + dz0]
        f1 = F[ai + dx1, aj + dy1, ak + dz1]
        cross = (f0 < 0.0) != (f1 < 0.0)
        if not np.any(cross):
            continue
        idx = np.nonzero(cross)[0]
        t = f0[idx] / (f0[idx] - f1[idx] + 1e-12)
        verts[idx, 0] += xs[ai[idx] + dx0] + t * (xs[ai[idx] + dx1] - xs[ai[idx] + dx0])
        verts[idx, 1] += ys[aj[idx] + dy0] + t * (ys[aj[idx] + dy1] - ys[aj[idx] + dy0])
        verts[idx, 2] += zs[ak[idx] + dz0] + t * (zs[ak[idx] + dz1] - zs[ak[idx] + dz0])
        counts[idx] += 1.0
    verts /= np.maximum(counts[:, None], 1.0)
    tris = []
    fx0 = neg[:-1, 1:-1, 1:-1]; fx1 = neg[1:, 1:-1, 1:-1]
    ei, ej, ek = np.nonzero(fx0 != fx1); ej += 1; ek += 1
    for a, b, c, d, fl in zip(vidx[ei, ej-1, ek-1], vidx[ei, ej, ek-1], vidx[ei, ej, ek], vidx[ei, ej-1, ek], neg[ei, ej, ek]):
        tris.extend([(a,b,c),(a,c,d)] if fl else [(a,c,b),(a,d,c)])
    fy0 = neg[1:-1, :-1, 1:-1]; fy1 = neg[1:-1, 1:, 1:-1]
    ei, ej, ek = np.nonzero(fy0 != fy1); ei += 1; ek += 1
    for a, b, c, d, fl in zip(vidx[ei-1, ej, ek-1], vidx[ei-1, ej, ek], vidx[ei, ej, ek], vidx[ei, ej, ek-1], neg[ei, ej, ek]):
        tris.extend([(a,b,c),(a,c,d)] if fl else [(a,c,b),(a,d,c)])
    fz0 = neg[1:-1, 1:-1, :-1]; fz1 = neg[1:-1, 1:-1, 1:]
    ei, ej, ek = np.nonzero(fz0 != fz1); ei += 1; ej += 1
    for a, b, c, d, fl in zip(vidx[ei-1, ej-1, ek], vidx[ei, ej-1, ek], vidx[ei, ej, ek], vidx[ei-1, ej, ek], neg[ei, ej, ek]):
        tris.extend([(a,b,c),(a,c,d)] if fl else [(a,c,b),(a,d,c)])
    return verts, np.array(tris, dtype=np.int32)

def taubin_smooth(verts, tris, iters=6, lam=0.45, mu=-0.48):
    n = len(verts)
    e0 = np.concatenate([tris[:, 0], tris[:, 1], tris[:, 2]])
    e1 = np.concatenate([tris[:, 1], tris[:, 2], tris[:, 0]])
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
    nx, ny, nz = 112, 144, 152
    xs = np.linspace(-0.22, 0.22, nx)
    ys = np.linspace(-0.30, 0.32, ny)
    zs = np.linspace(-0.03, 0.61, nz)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    F = eval_dog_sdf(X, Y, Z)
    verts, tris = surface_nets(F, xs, ys, zs)
    verts = taubin_smooth(verts, tris, iters=6)
    verts[:, 2] -= verts[:, 2].min()
    out_path = "/home/spark/wrong-stack/samples/playground_v4/dog_v5_sdf_hi.obj"
    write_obj(out_path, verts, tris)
    print(f"Built dog_v5_sdf_hi.obj in {time.time()-t0:.2f}s: V={len(verts)} F={len(tris)}")

if __name__ == "__main__":
    main()
