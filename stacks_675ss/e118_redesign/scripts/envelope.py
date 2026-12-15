# usage: python -I envelope.py <study routes/bore.csv>
# Envelope check for an upper that bends at constant curvature from the base heading (105.8 deg at s 72)
# to its mouth heading th_e, then runs the bell straight. Box frame of the study (offset +8), adjusted
# for the user's report that the E118 would not close: the real lid is taken as 42-44 mm above the filter.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, layout_path as L
WALL = 2.5
def rim(F, dL, th_e_deg, D1, r, ba, Dbody=None):
    th0 = F['th0']; th_e = np.radians(th_e_deg); Lt = 136.28 + dL - 72; Lb = Lt - ba*r
    Rc = Lb/abs(th0 - th_e) if abs(th0 - th_e) > 1e-6 else 1e9
    s, P, h = L.path(F['B0'], th0, 0., Rc, th_e, 0., 0., ds=.25) if Rc < 1e8 else L.path(F['B0'], th0, Lb, 1e3, th0, 0, 0)
    C = P[-1] + ba*r*np.array([np.cos(th_e), np.sin(th_e)])          # mouth centre (rim plane)
    Do = D1 + 2*r + 2*WALL; u = np.array([-np.sin(th_e), np.cos(th_e)])  # across the mouth, rear/up side
    top, low = C + Do/2*u, C - Do/2*u
    # body outer top along the arc (round body, OD = local bore + 2 wall, approximated by D1 + 2 wall)
    Db = (Dbody or D1) + 2*WALL
    body_top = (P + Db/2*np.c_[-np.sin(h), np.cos(h)])[:, 1].max()
    return dict(Rc=Rc, centre=C, rear_lip=top, front_lip=low, top=max(top[1], body_top), D_out=Do,
                axial_to_lid42=(42 - C[1])/max(np.sin(th_e), 1e-3))
if __name__ == '__main__':
    pass
    F = L.base_frame(sys.argv[1])
    print('F-like check (dL 0, 70 deg, D1 52.7, r 6.7):', {k: np.round(v, 1) for k, v in rim(F, 0, 70, 52.7, 6.7, 1.5).items()})
    for dL in (-10, 0, 10, 20, 30):
        for th in (70, 60, 50, 40):
            q = rim(F, dL, th, 53, 7, 1.5)
            print(dL, th, 'Rc', round(q['Rc']), 'centre', q['centre'].round(1), 'rear lip', q['rear_lip'].round(1), 'front lip', q['front_lip'].round(1), 'top', round(q['top'], 1), 'axial to 42 lid', round(q['axial_to_lid42'], 1))
