"""Diagnostic only (not used by the environment): quantify how much of the
current-induced yaw comes from `Crb @ nu` (absolute velocity) versus a variant
using `Crb @ nu_r`.  Also calibrate yaw-moment limits at the 5 m/s operating
point (Fx = 50 kN) used by the RL environment.
"""
import numpy as np
from mcsimpy.simulator.gunnerus import GunnerusManeuvering3DoF
from mcsimpy.utils import Rz, Smat, pipi

DT = 0.1
FX = 5e4


class GunnerusCrbRel(GunnerusManeuvering3DoF):
    """Variant with Crb evaluated at and applied to relative velocity.
    Only for diagnosing finding #1; the environment uses the unmodified class."""

    def x_dot(self, x, U_c, beta_c, tau):
        eta = x[:3]
        nu = x[3:]
        nu_c_n = U_c * np.array([np.cos(beta_c), np.sin(beta_c), 0])
        nu_c = Rz(eta[2]).T @ nu_c_n
        S = Smat([0, 0, nu[2]])
        dnu_c = (S @ Rz(eta[2])).T @ nu_c_n
        nu_r = nu - nu_c
        D = self._Dl + self._Du * abs(nu_r[0]) + self._Dv * abs(nu_r[1]) + self._Dr * abs(nu[2])
        Ca = self.Cor3(nu_r, self._Ma)
        Crb = self.Cor3(nu_r, self._Mrb)
        eta_dot = Rz(eta[2]) @ nu  # also uses local nu (finding #2)
        nu_dot = self._Minv @ (tau - D @ nu_r - Crb @ nu_r - Ca @ nu_r + self._Ma @ dnu_c)
        return np.concatenate([eta_dot, nu_dot])


def pd_hold(cls, Uc, beta_c, Kp=2e6, Kd=4e7, T=600.0, Mmax=5e5):
    v = cls(DT)
    v.set_nu(np.array([5.0, 0.0, 0.0]))
    log = []
    for _ in range(int(T / DT)):
        eta, nu = v.get_eta(), v.get_nu()
        Mz = float(np.clip(Kp * pipi(-eta[2]) - Kd * nu[2], -Mmax, Mmax))
        v.integrate(Uc, beta_c, np.array([FX, 0.0, Mz]))
        log.append([eta[2], nu[0], nu[1], nu[2], Mz])
    L = np.array(log)[-1000:]
    return np.rad2deg(L[:, 0].mean()), L[:, 4].mean(), L[:, 1].mean(), L[:, 2].mean()


print("PD heading hold at Fx=50kN, current 0.3 m/s from port (beta_c=+90):")
for cls in (GunnerusManeuvering3DoF, GunnerusCrbRel):
    psi, Mz, u, vv = pd_hold(cls, 0.3, np.pi / 2)
    print(f"  {cls.__name__:28s}: psi_ss={psi:7.3f} deg, Mz_ss={Mz:10.0f} Nm, u={u:.2f}, v={vv:.3f}")

print("\nOpen loop (Mz=0) at Fx=50kN, 300 s, current 0.3 m/s from port:")
for cls in (GunnerusManeuvering3DoF, GunnerusCrbRel):
    v = cls(DT)
    v.set_nu(np.array([5.0, 0.0, 0.0]))
    for _ in range(3000):
        v.integrate(0.3, np.pi / 2, np.array([FX, 0.0, 0.0]))
    print(f"  {cls.__name__:28s}: psi={np.rad2deg(v.get_eta()[2]):8.2f} deg, r={np.rad2deg(v.get_nu()[2]):.3f} deg/s")

print("\nTurning at Fx=50kN (steady state after 600 s):")
for Mz in [5e4, 1e5, 2e5, 5e5, 1e6]:
    v = GunnerusManeuvering3DoF(DT)
    v.set_nu(np.array([5.0, 0.0, 0.0]))
    for _ in range(6000):
        v.integrate(0.0, 0.0, np.array([FX, 0.0, Mz]))
    nu = v.get_nu()
    U = np.hypot(nu[0], nu[1])
    print(f"  Mz={Mz:8.0f} Nm -> r={np.rad2deg(nu[2]):.2f} deg/s, U={U:.2f} m/s, R={U/abs(nu[2]):.0f} m")

print("\nHeading step response 30 deg with PD (Kp=2e6, Kd=4e7, Mmax=5e5) at Fx=50kN:")
v = GunnerusManeuvering3DoF(DT)
v.set_nu(np.array([5.0, 0.0, 0.0]))
t_settle = None
for k in range(3000):
    eta, nu = v.get_eta(), v.get_nu()
    e = pipi(np.deg2rad(30) - eta[2])
    Mz = float(np.clip(2e6 * e - 4e7 * nu[2], -5e5, 5e5))
    v.integrate(0.0, 0.0, np.array([FX, 0.0, Mz]))
    if t_settle is None and abs(np.rad2deg(e)) < 1.0:
        t_settle = k * DT
print(f"  time to within 1 deg: {t_settle} s, final psi={np.rad2deg(v.get_eta()[2]):.2f}")
