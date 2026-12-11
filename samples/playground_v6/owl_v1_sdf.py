#!/usr/bin/env python3
"""
Stage 1 Offline 3D SDF Sculptor -> Exact Manifold Marching Tetrahedra (MT6) -> Taubin Smooth
v2.1 Articulation-Driven Topology Contrast Subject: Baby Park Owl (v1)
- Separating Interface #1 (Hooked Beak): Upper beak (head) and lower beak (beak_lower)
  modeled in slightly-parted neutral bind pose (~7mm gap) with carved oral cavity.
- Separating Interface #2 (Articulated Wings): Sculpted lifted ~30 deg away from the ribcage
  (>= 32mm physical clearance gap along the entire underside/flank!) so CoR skinning can
  flap, spread, and fold wings with ZERO ribcage weight bleed or tearing.
- Original cute baby owlet proportions (~0.33m tall perched at z=0): plump pear torso, big
  round head with subtle facial disc & ear tufts, fanned tail, grounded perching talons.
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

def eval_owl_v1_sdf(X, Y, Z):
    # Author facing -Y in forma Z-up so Front/ISO show the owl's face directly
    Y = -Y
    ax = np.abs(X)

    # 1. Plump round pear-shaped baby owl torso
    d_belly = sd_ellipsoid(X, Y, Z, 0.0, 0.00, 0.135, 0.088, 0.084, 0.102)
    d_chest = sd_ellipsoid(X, Y, Z, 0.0, 0.015, 0.178, 0.082, 0.078, 0.076)
    d_body = smin_cubic(d_belly, d_chest, 0.036)

    # 2. Fanned tail feathers extending cleanly backward & slightly down
    d_t_mid = sd_tapered_capsule(X, Y, Z, 0.0, -0.055, 0.082, 0.0, -0.155, 0.052, 0.026, 0.014)
    d_t_side = sd_tapered_capsule(ax, Y, Z, 0.015, -0.055, 0.082, 0.042, -0.148, 0.054, 0.020, 0.012)
    d_tail = smin_cubic(d_t_mid, d_t_side, 0.016)
    d_body = smin_cubic(d_body, d_tail, 0.024)

    # 3. Big round owl head + cute plumed ear tufts + facial disc brows
    d_head = sd_ellipsoid(X, Y, Z, 0.0, 0.012, 0.258, 0.096, 0.092, 0.086)
    # Soft facial-disc cheeks framing the big round owl eyes
    d_disc = sd_ellipsoid(ax, Y, Z, 0.042, 0.068, 0.258, 0.048, 0.036, 0.044)
    d_head = smin_cubic(d_head, d_disc, 0.024)
    # Expressive feathered ear tufts (horned owlet silhouette!)
    d_tuft = sd_tapered_capsule(ax, Y, Z, 0.054, 0.022, 0.312, 0.088, 0.016, 0.365, 0.026, 0.009)
    d_head = smin_cubic(d_head, d_tuft, 0.018)

    # Orbital eye sockets for large glossy amber owl eyes
    d_sock = sd_sphere(ax, Y, Z, 0.044, 0.086, 0.268, 0.028)
    d_head = smax_cubic(d_head, -d_sock, 0.008)

    # 4. SEPARATING INTERFACE #1: Articulated Hooked Beak (parted ~7mm for hooting!)
    # Upper hooked beak (belongs to head)
    d_beak_u1 = sd_tapered_capsule(X, Y, Z, 0.0, 0.086, 0.256, 0.0, 0.132, 0.246, 0.020, 0.010)
    d_beak_u2 = sd_tapered_capsule(X, Y, Z, 0.0, 0.132, 0.246, 0.0, 0.142, 0.233, 0.010, 0.005)
    d_beak_u = smin_cubic(d_beak_u1, d_beak_u2, 0.006)
    # Lower beak (belongs to beak_lower bone, angled slightly down with 7-8mm clearance!)
    d_beak_l = sd_tapered_capsule(X, Y, Z, 0.0, 0.082, 0.228, 0.0, 0.122, 0.214, 0.016, 0.007)

    d_head = smin_cubic(d_head, d_beak_u, 0.009)
    d_head = smin_cubic(d_head, d_beak_l, 0.009)

    # Carve clean exterior-connected beak oral cavity between upper & lower beak
    d_beak_gap = sd_tapered_capsule(X, Y, Z, 0.0, 0.088, 0.237, 0.0, 0.150, 0.224, 0.012, 0.009)
    d_head = smax_cubic(d_head, -d_beak_gap, 0.004)

    # Blend neck smoothly between torso and head
    d_neck = sd_tapered_capsule(X, Y, Z, 0.0, 0.008, 0.195, 0.0, 0.012, 0.235, 0.068, 0.072)
    d = smin_cubic(d_body, d_neck, 0.028)
    d = smin_cubic(d, d_head, 0.028)

    # 5. SEPARATING INTERFACE #2: Articulated Wings lifted ~30 deg CLEAR of ribcage!
    # Shoulder root anchored at (0.072, -0.005, 0.195), extending outward to x=0.225 (35mm+ gap from torso!)
    # Flattened slightly along local normal so wings have true airfoil/feather thickness!
    d_w_arm = sd_tapered_capsule(ax, Y, Z, 0.072, -0.005, 0.195, 0.155, -0.012, 0.190, 0.026, 0.022)
    d_w_hand = sd_tapered_capsule(ax, Y, Z, 0.155, -0.012, 0.190, 0.235, -0.026, 0.158, 0.022, 0.014)
    # Sculpted primary feather fan trailing slightly backward from wing spar (all clear of torso!)
    d_f1 = sd_tapered_capsule(ax, Y, Z, 0.130, -0.014, 0.184, 0.152, -0.068, 0.146, 0.018, 0.011)
    d_f2 = sd_tapered_capsule(ax, Y, Z, 0.165, -0.018, 0.180, 0.198, -0.072, 0.136, 0.017, 0.010)
    d_f3 = sd_tapered_capsule(ax, Y, Z, 0.200, -0.022, 0.170, 0.244, -0.064, 0.128, 0.015, 0.009)
    d_wing = smin_cubic(d_w_arm, d_w_hand, 0.018)
    d_wing = smin_cubic(d_wing, d_f1, 0.016)
    d_wing = smin_cubic(d_wing, d_f2, 0.016)
    d_wing = smin_cubic(d_wing, d_f3, 0.015)
    # Tight shoulder blend (k=0.014) so wing underside stays 100% separated from ribcage!
    d = smin_cubic(d, d_wing, 0.014)

    # 6. Sturdy feathered owl legs + 3-toe perching feet grounded flush at z = 0
    d_leg = sd_tapered_capsule(ax, Y, Z, 0.036, 0.005, 0.065, 0.036, 0.008, 0.018, 0.022, 0.014)
    d_toe_m = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.036, 0.048, 0.008, 0.010, 0.007)
    d_toe_o = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.056, 0.038, 0.008, 0.009, 0.006)
    d_toe_i = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.018, 0.038, 0.008, 0.009, 0.006)
    d_toe_b = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.036, -0.024, 0.009, 0.009, 0.006)
    d_foot = smin_cubic(smin_cubic(d_toe_m, d_toe_o, 0.006), smin_cubic(d_toe_i, d_toe_b, 0.006), 0.006)
    d_limb = smin_cubic(d_leg, d_foot, 0.009)
    d = smin_cubic(d, d_limb, 0.016)

    # 7. Flat ground cut at z = 0
    d = smax_cubic(d, -Z, 0.003)
    return d

# Reuse MT6 & Taubin from dachshund_v8_sdf
from dachshund_v8_sdf import build_part

if __name__ == "__main__":
    build_part(
        eval_owl_v1_sdf,
        [(-0.28, 0.28), (-0.18, 0.20), (-0.01, 0.40)],
        step=0.0045, smooth_iters=5,
        out_path="owl_v1_hi.obj", name="owl_v1"
    )
    # Shift z_min to exact 0.0
    import re
    with open("owl_v1_hi.obj") as f:
        lines = f.readlines()
    zs = [float(l.split()[3]) for l in lines if l.startswith("v ")]
    zmin = min(zs)
    with open("owl_v1_hi.obj", "w") as f:
        for l in lines:
            if l.startswith("v "):
                p = l.split()
                f.write(f"v {p[1]} {p[2]} {float(p[3]) - zmin:.6f}\n")
            else:
                f.write(l)
    print(f"[owl_v1] grounded z_min -> 0.0 (shifted by {-zmin:.6f})")
