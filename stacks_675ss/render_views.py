"""Pictures for the stack package: bend-plane sections with the joint, and a 3-runner layout."""
import copy
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import build_stacks as bs

BG, FG, MUTED, GRID = "#12181f", "#e8edf2", "#9aa7b4", "#26313c"
C_NEW, C_STOCK, C_KEEP, C_RUB = "#5ad1c1", "#f2a65a", "#b9a6ff", "#7fbf9a"


def _section_xz(m):
    tm = bs.to_trimesh(m)
    sec = tm.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    return [] if sec is None else [d[:, [0, 2]] for d in sec.discrete]


def _rubber_outline(cfg):
    c = cfg["cut"]
    rc, rod = c["bore_id"] / 2, c["rubber_od"] / 2
    rod_, a, b, z_eq, _ = bs.bead_geometry(c)
    zb = z_eq - b
    t = np.linspace(-math.pi / 2, math.pi / 2, 40)
    bead = [(rod_ + a * np.cos(tt), z_eq + b * np.sin(tt)) for tt in t]
    out = [(rod, 0.0)] + bead[::-1] + [(c["rubber_od_below_bead"] / 2, zb - c["gap_below_bead"]),
                                     (c["rubber_od_below_bead"] / 2 + 9, zb - c["gap_below_bead"]),
                                     (c["rubber_od_below_bead"] / 2 + 9, zb - c["gap_below_bead"] - 3),
                                     (c["rubber_od_below_bead"] / 2, zb - c["gap_below_bead"] - 3),
                                     (c["rubber_od_below_bead"] / 2, -22)]
    inner = [(rc, 0.0), (rc, -22)]
    return out, inner


def _style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(True, color=GRID, lw=0.6)


def sections(cfg, parts, keeper_half, views, solid="cand", dashed="ctrl"):
    tags = {"cand": cfg["candidate"]["name"], "vent": cfg["venturi"]["name"], "ctrl": "stock-shape control"}
    tags.update({f"set:{k}": k for k in cfg.get("sets", {})})
    name = tags[solid]
    fig, axs = plt.subplots(1, 3, figsize=(16, 7.6), facecolor=BG)
    out, inner = _rubber_outline(cfg)
    kprof, kinfo = bs.keeper_profile(cfg, cfg["cut"]["bore_id"] / 2)
    collar = solid.startswith("set:") and all(bs.set_runner(cfg, solid, r).get("base") == "collar" for r in bs.RUNNERS)
    for ax, rn in zip(axs, bs.RUNNERS):
        _style(ax)
        for sgn in (1, -1):
            ax.plot([sgn * x for x, _ in out], [z for _, z in out], color=C_RUB, lw=1.6)
            ax.plot([sgn * x for x, _ in inner], [z for _, z in inner], color=C_RUB, lw=1.6)
            if not collar:
                kp = np.array(kprof + [kprof[0]])
                ax.fill(sgn * kp[:, 0], kp[:, 1], color=C_KEEP, alpha=0.55, lw=0)
        for kind, col, ls, lw in ((dashed, C_STOCK, "--", 1.3), (solid, C_NEW, "-", 2.0)):
            for poly in _section_xz(parts[(kind, rn)][0]):
                ax.plot(poly[:, 0], poly[:, 1], color=col, ls=ls, lw=lw)
        cl = parts[(solid, rn)][1]
        cl0 = parts[("ctrl", rn)][1]
        s = np.linspace(0, cl.H, 200)
        pc = np.array([cl.frame(x)[0] for x in s])
        ax.plot(pc[:, 0], pc[:, 2], color=C_NEW, lw=0.7, ls=":")
        ax.axhline(0, color=FG, lw=0.6, ls=(0, (4, 3)))
        ax.text(-58, 1.2, "cut", color=FG, fontsize=8)
        d = cl.H - cl0.H
        ax.set_title(f"{rn}:  {name} {cl.H:.1f} mm  (stock {cl0.H:.1f}, {d:+.0f})", color=FG, fontsize=11)
        ax.set_aspect("equal")
        ax.set_xlim(-60, 95)
        ax.set_ylim(-25, 105)
    fig.suptitle(f"675SS cut-line stacks {name}: section through each runner's bend plane (mm)",
                 color=FG, fontsize=14, x=0.01, ha="left")
    fig.text(0.01, 0.015, f"teal = {name}   dashed orange = {tags[dashed]}   " + ("slotted hose-clamp collar is part of the stack   " if collar else "violet = band keeper   ") +
             "green = factory rubber (bead + floor flange sketched)   all sizes EST until measured",
             color=MUTED, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(os.path.join(views, f"sections_{name}.png"), dpi=130, facecolor=BG)
    plt.close(fig)


def joint_detail(cfg, parts, views):
    """Close-up of the joint: stack base, keeper, rubber stub and bead."""
    fig, ax = plt.subplots(figsize=(8, 6.2), facecolor=BG)
    _style(ax)
    out, inner = _rubber_outline(cfg)
    kprof, kinfo = bs.keeper_profile(cfg, cfg["cut"]["bore_id"] / 2)
    kp = np.array(kprof + [kprof[0]])
    ax.fill(kp[:, 0], kp[:, 1], color=C_KEEP, alpha=0.6, lw=0, label="split keeper (2 halves)")
    ax.plot([x for x, _ in out], [z for _, z in out], color=C_RUB, lw=2, label="factory rubber")
    ax.plot([x for x, _ in inner], [z for _, z in inner], color=C_RUB, lw=2)
    for poly in _section_xz(parts[("cand", "C")][0]):
        sel = poly[:, 0] > 0
        ax.plot(np.where(sel, poly[:, 0], np.nan), poly[:, 1], color=C_NEW, lw=2)
    g0, g1 = kinfo["groove"]
    ax.add_patch(plt.Rectangle((kinfo["r_out"] - 0.8, g0 + 0.8), 1.4, g1 - g0 - 1.6, color="#ffc861", alpha=0.9,
                               lw=0, label="boot band"))
    ax.axhline(0, color=FG, lw=0.6, ls=(0, (4, 3)))
    ax.annotate("flush bore, flat printed face on the cut rubber", (22.6, 0.2), (2, 9), color=FG, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.annotate("45° cone: band squeeze pushes the stack down = seal + lock", (26.5, 2.6), (14, 13), color=FG,
                fontsize=9, arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.annotate("V-groove cradles the molded bead", (28.0, kinfo["z_eq"]), (36, -9), color=FG, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.set_aspect("equal")
    ax.set_xlim(0, 50)
    ax.set_ylim(-16, 16)
    ax.set_title("Joint at the cut line (half section, mm)", color=FG, fontsize=13, loc="left")
    ax.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(views, "joint_detail.png"), dpi=140, facecolor=BG)
    plt.close(fig)


def collar_detail(cfg, parts, views, kind):
    """Close-up of the slotted hose-clamp collar on the cut rubber (half section through a finger and a slot)."""
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.2), facecolor=BG)
    out, inner = _rubber_outline(cfg)
    _, info = bs.collar_profile(cfg, cfg["cut"]["bore_id"] / 2)
    m = parts[(kind, "C")][0]
    tm = bs.to_trimesh(m)
    n = cfg["build"].get("collar_slots", 8)
    for ax, (ang, ttl) in zip(axs, ((0.0, "through a finger"), (180.0 / n, "through a slot"))):
        _style(ax)
        a = np.radians(ang)
        sec = tm.section(plane_origin=[0, 0, 0], plane_normal=[-np.sin(a), np.cos(a), 0])
        if sec is not None:
            for d in sec.discrete:
                r = d[:, 0] * np.cos(a) + d[:, 1] * np.sin(a)
                ax.plot(np.where(r > 0, r, np.nan), d[:, 2], color=C_NEW, lw=2)
        ax.plot([x for x, _ in out], [z for _, z in out], color=C_RUB, lw=2, label="factory rubber (stub, molded bead, floor flange)")
        ax.plot([x for x, _ in inner], [z for _, z in inner], color=C_RUB, lw=2)
        g0, g1 = info["groove"]
        ax.add_patch(plt.Rectangle((info["rco"] - 0.4, g0 + 0.1), 1.6, g1 - g0 + 1.6, color="#ffc861", alpha=0.85, lw=0,
                                   label="hose clamp band"))
        ax.axhline(0, color=FG, lw=0.6, ls=(0, (4, 3)))
        ax.text(1, 0.4, "cut line", color=FG, fontsize=8)
        ax.set_aspect("equal"); ax.set_xlim(0, 45); ax.set_ylim(-14, 14)
        ax.set_title(f"Collar section {ttl}", color=FG, fontsize=11, loc="left")
    axs[0].annotate("flat ledge seals on the cut face, bore flush", (23.0, 0.1), (3, 8), color=FG, fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=MUTED))
    axs[0].annotate("45° cone seats on top of the bead", (26.6, info["z_cone"][0] - 1.2), (31, 9), color=FG, fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=MUTED))
    axs[0].legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8)
    fig.suptitle(f"Slotted hose-clamp collar at the cut line: {n} slots, fingers {info['finger_len']:.1f} mm long, "
                 f"collar OD {2 * info['rco']:.1f} mm (all sizes EST until measured)", color=FG, fontsize=12, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(views, "collar_detail.png"), dpi=140, facecolor=BG)
    plt.close(fig)


def _add_mesh(ax, tm, color, light=np.array([0.4, -0.5, 0.75])):
    light = light / np.linalg.norm(light)
    tri = tm.vertices[tm.faces]
    nrm = tm.face_normals
    shade = 0.35 + 0.65 * np.clip(nrm @ light, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    fc = np.clip(base[None, :] * shade[:, None], 0, 1)
    pc = Poly3DCollection(tri, facecolors=fc, edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)


def layout(cfg, views):
    name = cfg["candidate"]["name"]
    lo = copy.deepcopy(cfg)
    lo["build"]["segments"], lo["build"]["station_step"] = 48, 1.5
    P = cfg["build"]["pitch"]
    halves, _ = bs.build_keeper(lo)
    keeper = bs.to_trimesh(halves[0] + halves[1])
    fig = plt.figure(figsize=(7 * (3 + len(cfg.get("sets", {}))), 7), facecolor=BG)
    sets = (("cand", name, 22, -62), ("vent", cfg["venturi"]["name"] + " (venturi test)", 22, -62),
            ("ctrl", "stock-shape control", 22, -62)) + tuple((f"set:{k}", f"{k} (optimised set)", 22, -62)
                                                              for k in cfg.get("sets", {}))
    for k, (kind, ttl, el, az) in enumerate(sets):
        ax = fig.add_subplot(1, len(sets), k + 1, projection="3d", facecolor=BG)
        for i, rn in enumerate(bs.RUNNERS):
            m = bs.build_stack(lo, rn, kind)[0]
            tm = bs.to_trimesh(m)
            tm.apply_translation([0, (i - 1) * P, 0])
            _add_mesh(ax, tm, {"cand": C_NEW, "vent": "#6fb7ff", "ctrl": C_STOCK}.get(kind, "#c792ea"))
            kt = keeper.copy()
            kt.apply_translation([0, (i - 1) * P, 0])
            _add_mesh(ax, kt, C_KEEP)
        ax.set_xlim(-30, 60)
        ax.set_ylim(-100, 100)
        ax.set_zlim(-8, 90)
        ax.set_box_aspect((90, 200, 98), zoom=1.35)
        ax.view_init(el, az)
        ax.set_axis_off()
        ax.set_title(ttl, color=FG, fontsize=12)
    fig.suptitle("Three runners at 77 mm pitch (L-C-R), keepers on; heights from each runner's own cut",
                 color=FG, fontsize=13, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(os.path.join(views, f"layout_{name}.png"), dpi=120, facecolor=BG)
    plt.close(fig)


def venturi_cutaway(cfg, parts, views):
    """Bore diameter along each runner, cut to crest: TE1 vs TE1V vs stock shape."""
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.6), facecolor=BG, sharey=True)
    for ax, rn in zip(axs, bs.RUNNERS):
        _style(ax)
        for kind, col, ls, lab in (("ctrl", C_STOCK, "--", "stock shape"), ("cand", C_NEW, "-", cfg["candidate"]["name"]),
                                   ("vent", "#6fb7ff", "-", cfg["venturi"]["name"])):
            m, cl, rf, lip = parts[(kind, rn)]
            s = np.linspace(0, cl.H - lip["un"], 300)
            ax.plot(s, [2 * rf(x) for x in s], color=col, ls=ls, lw=2, label=lab)
            # lip region: S-curve from neck to clear mouth
            u = np.linspace(lip["un"], lip["rr"], 30)
            rm, rnk, rr, un = lip["rm"], lip["rn"], lip["rr"], lip["un"]
            d = [2 * (rnk + (rm - rnk) * (1 + math.cos(math.pi * (x - rr) / (un - rr))) / 2) if un > rr else 2 * rm for x in u]
            ax.plot(cl.H - u, d, color=col, ls=ls, lw=2)
        s_t, r_t = bs.venturi_throat(cfg, parts[("vent", rn)][1])
        ax.annotate(f"throat {2 * r_t:.0f} mm", (s_t, 2 * r_t), (s_t - 8, 2 * r_t - 2.2), color=FG, fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=MUTED))
        ax.set_title(f"{rn}", color=FG)
        ax.set_xlabel("mm above the cut  (air flows right to left)", color=MUTED, fontsize=9)
        ax.set_ylim(41, 58)
    axs[0].set_ylabel("bore diameter (mm)", color=MUTED)
    axs[0].legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
    fig.suptitle("Bore along each runner: the venturi test set against TE1 and the stock shape (to the clear mouth)",
                 color=FG, fontsize=13, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(views, "bore_profiles.png"), dpi=130, facecolor=BG)
    plt.close(fig)


def render(cfg, parts, halves, guide_halves, kinfo, views):
    sections(cfg, parts, halves[0], views)
    sections(cfg, parts, halves[0], views, solid="vent", dashed="cand")
    for k in cfg.get("sets", {}):
        sections(cfg, parts, halves[0], views, solid=f"set:{k}", dashed="ctrl")
        if all(bs.set_runner(cfg, f"set:{k}", r).get("base") == "collar" for r in bs.RUNNERS):
            collar_detail(cfg, parts, views, f"set:{k}")
    venturi_cutaway(cfg, parts, views)
    joint_detail(cfg, parts, views)
    layout(cfg, views)
    print("views written to", views)
