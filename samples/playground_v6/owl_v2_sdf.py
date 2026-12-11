#!/usr/bin/env python3
"""
Stage 1 Close-Up Quality Upgrade: Baby Park Owl (v2)
Fixes every defect caught in Close-Up Audit v1:
- True broad, curved avian paddle wings (continuous layered feather-cloak airfoil with subtle
  scalloped trailing edge — ZERO spaced-out monkey fingers!) held clear of ribcage for
  clean folding & flapping.
- Cleaner neck/shoulder transition so folding wings never pulls the facial disc cheeks.
- Slightly fuller, crisper hooked upper/lower beak with 7mm neutral bind-pose oral gap.
"""
import numpy as np
from dachshund_v8_sdf import smin_cubic, smax_cubic, sd_sphere, sd_ellipsoid, sd_tapered_capsule, build_part

def eval_owl_v2_sdf(X, Y, Z):
    # Author facing -Y in forma Z-up so Front/ISO show the owl face directly
    Y = -Y
    ax = np.abs(X)

    # 1. Plump round owlet torso with gentle neck waist (prevents shoulder->cheek weight bleed)
    d_belly = sd_ellipsoid(X, Y, Z, 0.0, 0.004, 0.128, 0.088, 0.082, 0.098)
    d_chest = sd_ellipsoid(X, Y, Z, 0.0, 0.014, 0.172, 0.076, 0.074, 0.068)
    d_body = smin_cubic(d_belly, d_chest, 0.032)

    # 2. Clean overlapping fanned tail feathers (broad cohesive fan, not spaced sticks)
    tz = 0.062 + (Z - 0.062) * 2.2
    d_t_mid = sd_tapered_capsule(X, Y, tz, 0.0, -0.055, 0.068, 0.0, -0.148, 0.044, 0.032, 0.022)
    d_t_side = sd_tapered_capsule(ax, Y, tz, 0.014, -0.055, 0.068, 0.036, -0.138, 0.046, 0.024, 0.017)
    d_tail = smin_cubic(d_t_mid, d_t_side, 0.016)
    d_body = smin_cubic(d_body, d_tail, 0.022)

    # 3. Expressive round baby owl head + sculpted heart-shaped facial disc + plush ear tufts
    d_head = sd_ellipsoid(X, Y, Z, 0.0, 0.012, 0.264, 0.098, 0.090, 0.084)
    # Soft facial disc rim framing the eyes
    d_disc = sd_ellipsoid(ax, Y, Z, 0.044, 0.066, 0.266, 0.050, 0.034, 0.046)
    d_head = smin_cubic(d_head, d_disc, 0.022)
    # Cute swept-back feathered ear tufts
    d_tuft = sd_tapered_capsule(ax, Y, Z, 0.052, 0.018, 0.318, 0.086, -0.004, 0.368, 0.028, 0.010)
    d_head = smin_cubic(d_head, d_tuft, 0.018)

    # Smooth brow ridge bridging above eyes into beak
    d_brow = sd_tapered_capsule(ax, Y, Z, 0.008, 0.088, 0.282, 0.066, 0.072, 0.304, 0.016, 0.013)
    d_head = smin_cubic(d_head, d_brow, 0.012)

    # Orbital sockets for large glossy amber owl eyes
    d_sock = sd_sphere(ax, Y, Z, 0.045, 0.084, 0.270, 0.027)
    d_head = smax_cubic(d_head, -d_sock, 0.007)

    # 4. SEPARATING INTERFACE #1: Fuller hooked upper beak + lower beak (~7mm clean gap)
    d_beak_u1 = sd_tapered_capsule(X, Y, Z, 0.0, 0.084, 0.262, 0.0, 0.128, 0.252, 0.021, 0.011)
    d_beak_u2 = sd_tapered_capsule(X, Y, Z, 0.0, 0.128, 0.252, 0.0, 0.136, 0.236, 0.011, 0.005)
    d_beak_u = smin_cubic(d_beak_u1, d_beak_u2, 0.006)
    d_beak_l = sd_tapered_capsule(X, Y, Z, 0.0, 0.080, 0.232, 0.0, 0.118, 0.219, 0.016, 0.008)
    d_head = smin_cubic(d_head, d_beak_u, 0.008)
    d_head = smin_cubic(d_head, d_beak_l, 0.008)
    d_beak_gap = sd_tapered_capsule(X, Y, Z, 0.0, 0.086, 0.242, 0.0, 0.146, 0.230, 0.011, 0.009)
    d_head = smax_cubic(d_head, -d_beak_gap, 0.004)

    # Distinct tapered neck between torso and head (clean separation from shoulder!)
    d_neck = sd_tapered_capsule(X, Y, Z, 0.0, 0.008, 0.192, 0.0, 0.012, 0.234, 0.060, 0.064)
    d = smin_cubic(d_body, d_neck, 0.024)
    d = smin_cubic(d, d_head, 0.024)

    # 5. SEPARATING INTERFACE #2: TRUE BROAD CURVED AVIAN PADDLE WINGS (ZERO MONKEY FINGERS!)
    # Sculpted as a smooth flattened airfoil paddle extending outward & slightly swept back,
    # with a continuous scalloped trailing feather edge and >=32mm clearance from torso!
    # Flatten locally in Z around wing camber curve so wing has crisp avian blade profile
    camber_z = 0.180 - 0.028 * np.clip((ax - 0.080) / 0.155, 0.0, 1.0)**1.5
    wz = camber_z + (Z - camber_z) * 2.35
    # Broad continuous wing blade (leading edge + mid covert + trailing flight feathers merged solidly!)
    d_w_lead = sd_tapered_capsule(ax, Y, wz, 0.076,  0.008, 0.182, 0.228, -0.018, 0.156, 0.026, 0.016)
    d_w_mid  = sd_tapered_capsule(ax, Y, wz, 0.095, -0.012, 0.178, 0.232, -0.044, 0.154, 0.032, 0.020)
    d_w_back = sd_tapered_capsule(ax, Y, wz, 0.105, -0.032, 0.174, 0.214, -0.066, 0.154, 0.028, 0.018)
    # Soft rounded wingtip feather cap
    d_w_tip  = sd_ellipsoid(ax, Y, wz, 0.226, -0.038, 0.155, 0.036, 0.032, 0.018)
    d_wing = smin_cubic(d_w_lead, d_w_mid, 0.024)
    d_wing = smin_cubic(d_wing, d_w_back, 0.024)
    d_wing = smin_cubic(d_wing, d_w_tip, 0.020)

    # Tight shoulder blend (k=0.012) anchored below neck so folding hugs the torso like a feathered cloak!
    d = smin_cubic(d, d_wing, 0.012)

    # 6. Fluffy feathered owlet legs + grounded perching feet (z = 0)
    d_leg = sd_tapered_capsule(ax, Y, Z, 0.036, 0.005, 0.064, 0.036, 0.008, 0.018, 0.024, 0.015)
    d_toe_m = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.036, 0.046, 0.008, 0.010, 0.007)
    d_toe_o = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.054, 0.036, 0.008, 0.009, 0.006)
    d_toe_i = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.018, 0.036, 0.008, 0.009, 0.006)
    d_toe_b = sd_tapered_capsule(ax, Y, Z, 0.036, 0.008, 0.012, 0.036, -0.022, 0.009, 0.009, 0.006)
    d_foot = smin_cubic(smin_cubic(d_toe_m, d_toe_o, 0.006), smin_cubic(d_toe_i, d_toe_b, 0.006), 0.006)
    d = smin_cubic(d, smin_cubic(d_leg, d_foot, 0.009), 0.016)

    # 7. Flat ground cut at z = 0
    d = smax_cubic(d, -Z, 0.003)
    return d

if __name__ == "__main__":
    build_part(
        eval_owl_v2_sdf,
        [(-0.28, 0.28), (-0.18, 0.18), (-0.01, 0.40)],
        step=0.0044, smooth_iters=5,
        out_path="owl_v2_hi.obj", name="owl_v2"
    )
    with open("owl_v2_hi.obj") as f:
        lines = f.readlines()
    zs = [float(l.split()[3]) for l in lines if l.startswith("v ")]
    zmin = min(zs)
    with open("owl_v2_hi.obj", "w") as f:
        for l in lines:
            if l.startswith("v "):
                p = l.split()
                f.write(f"v {p[1]} {p[2]} {float(p[3]) - zmin:.6f}\n")
            else:
                f.write(l)
    print(f"[owl_v2] grounded z_min -> 0.0 (shifted by {-zmin:.6f})")
