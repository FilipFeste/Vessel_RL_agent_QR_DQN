"""Phase 1: characterise GunnerusManeuvering3DoF (mcsimpy @ 3348bf1).

Prints mass/damping parameters, measures RK4 steps/s, runs a surge step
response, a turning circle and the "current-induced yaw" check from CLAUDE.md,
first open loop and then with a PD heading controller.
"""
import sys, time, pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from mcsimpy.simulator.gunnerus import GunnerusManeuvering3DoF
from mcsimpy.utils import pipi

DT = 0.1


def fresh():
    return GunnerusManeuvering3DoF(DT)


v = fresh()
np.set_printoptions(precision=3, suppress=True, linewidth=120)
print("keys:", list(v.data.keys()))
print("Mrb=\n", v._Mrb)
print("Ma=\n", v._Ma)
print("Dl=\n", v._Dl)
print("Du=\n", v._Du)
print("Dv=\n", v._Dv)
print("Dr=\n", v._Dr)
print("ref_vel:", v._ref_vel)
for k, val in v.data.items():
    if k not in ("Mrb", "Ma", "Dl", "Du", "Dv", "Dr"):
        print(k, "=", val)

# --- steps/s ---
v = fresh()
tau = np.array([5e4, 0.0, 0.0])
n = 5000
t0 = time.perf_counter()
for _ in range(n):
    v.integrate(0.0, 0.0, tau)
print(f"\nRK4 steps/s: {n / (time.perf_counter() - t0):.0f}")

# --- surge step response: find tau_x giving ~ 5 m/s steady state ---
print("\nSurge step responses (600 s):")
for Fx in [2e4, 5e4, 1e5, 2e5]:
    v = fresh()
    for _ in range(6000):
        v.integrate(0.0, 0.0, np.array([Fx, 0.0, 0.0]))
    print(f"  Fx={Fx:8.0f} N -> u_ss={v.get_nu()[0]:.2f} m/s, v={v.get_nu()[1]:.3f}")

# --- turning circle: surge force + yaw moment ---
print("\nTurning circle (Fx=1e5, 600 s):")
for Mz in [1e5, 3e5, 1e6]:
    v = fresh()
    xs = []
    for _ in range(6000):
        v.integrate(0.0, 0.0, np.array([1e5, 0.0, Mz]))
        xs.append(v.get_eta()[:2].copy())
    xs = np.array(xs[-2000:])
    nu = v.get_nu()
    r = nu[2]
    U = np.hypot(nu[0], nu[1])
    print(f"  Mz={Mz:8.0f} Nm -> r={np.rad2deg(r):.2f} deg/s, U={U:.2f} m/s, R≈{U/abs(r) if r else np.inf:.0f} m")

# --- current-induced yaw check, open loop ---
print("\nOpen loop with Fx=1e5, Mz=0, 600 s, current 0.2 m/s from port (beta_c=+90 deg, NED):")
for Uc in [0.0, 0.2, 0.5]:
    v = fresh()
    for _ in range(6000):
        v.integrate(Uc, np.pi / 2, np.array([1e5, 0.0, 0.0]))
    eta, nu = v.get_eta(), v.get_nu()
    print(f"  Uc={Uc}: psi={np.rad2deg(eta[2]):8.2f} deg, r={np.rad2deg(nu[2]):.3f} deg/s, u={nu[0]:.2f}, v={nu[1]:.3f}, pos={eta[:2]}")


# --- with PD heading controller holding psi=0 ---
def run_pd(Uc, beta_c, Kp, Kd, T=600.0, Mmax=1e6):
    v = fresh()
    log = []
    for _ in range(int(T / DT)):
        eta, nu = v.get_eta(), v.get_nu()
        e = pipi(0.0 - eta[2])
        Mz = np.clip(Kp * e - Kd * nu[2], -Mmax, Mmax)
        v.integrate(Uc, beta_c, np.array([1e5, 0.0, Mz]))
        log.append([eta[0], eta[1], eta[2], nu[0], nu[1], nu[2], Mz])
    return np.array(log)


print("\nPD heading hold psi=0 with current (Kp=2e6, Kd=4e7):")
for Uc, bc, name in [(0.0, 0.0, "no current"), (0.2, np.pi / 2, "0.2 from port(+y)"), (0.2, -np.pi / 2, "0.2 from stbd(-y)"), (0.5, np.pi / 2, "0.5 from port")]:
    L = run_pd(Uc, bc, 2e6, 4e7)
    last = L[-1000:]
    print(f"  {name:18s}: psi_mean={np.rad2deg(last[:,2].mean()):7.3f} deg, Mz_mean={last[:,6].mean():10.0f} Nm, v_mean={last[:,4].mean():.3f} m/s, u={last[:,3].mean():.2f}, drift y/600s={L[-1,1]:.1f} m")
