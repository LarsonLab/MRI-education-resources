import numpy as np
import matplotlib.pyplot as plt


def loop_coil_field(radius, I, flag_2d=0, center=(0, 0, 0), normal=(0, 1, 0),
                    xp=None, yp=None, zp=None):
    """
    Uses Biot-Savart law to evaluate the magnetic field of a circular (or elliptical) loop coil.
    By default the coil is centered at the origin in the X-Z plane (normal along +Y).

    Parameters:
        radius (float or list): Radius of the coil. A pair gives [x-radius, z-radius] of an
            ellipse in the coil's local frame.
        I (float): Current in the coil.
        flag_2d (int, optional): If 1, only compute the field in the z = 0 plane (faster),
            unless zp is given. Default is 0.
        center (sequence, optional): (x, y, z) location of the coil center. Default (0, 0, 0).
        normal (sequence, optional): (x, y, z) vector normal to the coil plane; sets the
            orientation and current direction (right-hand rule). Default (0, 1, 0).
        xp, yp, zp (array-like, optional): Coordinates at which the field is evaluated.
            Default is 51 points spanning +/- 2*max(radius).

    Returns:
        BX, BY, BZ (numpy arrays): Field components, shape (len(yp), len(xp), len(zp)).
        xp, yp, zp (numpy arrays): Locations at which the magnetic field vector was evaluated.

    Also plots the field in the slice closest to z = 0. The red 'x' markers are the coil's points
    (after applying center and normal) projected onto the x-y plane, so a tilted or off-plane coil
    appears as its projection, not its intersection with the slice.

    Contributions from https://www.mathworks.com/matlabcentral/fileexchange/42329-magnetic-field-of-a-circular-current-loop-using-biot-savart-s-law and Peder E. Z. Larson
    """
    if np.isscalar(radius):
        radius = [radius, radius]

    # Coil geometry: built in the X-Z plane, then rotated and translated
    N = 25  # Number of points on the coil
    u0 = 1  # Permeability constant (simplified to 1 for this example)
    phi = np.linspace(-np.pi / 2, 3 * np.pi / 2, N)  # first and last points coincide

    C = np.stack([radius[0] * np.cos(phi), np.zeros(N), radius[1] * np.sin(phi)])  # 3 x N

    # Rotation taking the default normal (+Y) to the requested normal
    n = np.asarray(normal, dtype=float)
    n = n / np.linalg.norm(n)
    y0 = np.array([0.0, 1.0, 0.0])
    v = np.cross(y0, n)
    c = np.dot(y0, n)
    if np.linalg.norm(v) < 1e-12:
        Rot = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])  # 180 degrees about X
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        Rot = np.eye(3) + vx + vx @ vx / (1 + c)
    C = Rot @ C + np.asarray(center, dtype=float).reshape(3, 1)

    mid = 0.5 * (C[:, :-1] + C[:, 1:]).T  # segment midpoints (N-1, 3)
    dl = np.diff(C, axis=1).T             # current elements (N-1, 3)

    # Evaluation grid
    max_plot = max(radius) * 2
    Nplot = 51
    if xp is None:
        xp = np.linspace(-max_plot, max_plot, Nplot)
    if yp is None:
        yp = np.linspace(-max_plot, max_plot, Nplot)
    if zp is None:
        zp = np.array([0.0]) if flag_2d == 1 else np.linspace(-max_plot, max_plot, Nplot)
    xp, yp, zp = np.atleast_1d(xp), np.atleast_1d(yp), np.atleast_1d(zp)

    X, Y, Z = np.meshgrid(xp, yp, zp)
    pts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)  # (M, 3)

    B = np.zeros_like(pts)
    for k, p in enumerate(pts):
        # R is the vector from each current element to the field point
        R = p - mid
        Rmag = np.linalg.norm(R, axis=1)
        # Biot-Savart law
        B[k] = np.sum((I * u0 / (4 * np.pi * Rmag**3))[:, None] * np.cross(dl, R), axis=0)

    BX = B[:, 0].reshape(X.shape)
    BY = B[:, 1].reshape(X.shape)
    BZ = B[:, 2].reshape(X.shape)
    Bmag = np.sqrt(BX**2 + BY**2 + BZ**2)

    # Plotting: slice closest to z = 0, with the coil projected onto it
    Iz = np.argmin(np.abs(zp))
    fig, axs = plt.subplots(2, 2, figsize=(10, 8), num='Magnetic Field Components')

    for ax, data, title in zip(axs.ravel(), [BX, BY, BZ, Bmag], ['$B_X$', '$B_Y$', '$B_Z$', '$|B|$']):
        ax.contour(xp, yp, data[:, :, Iz], 50)
        ax.plot(C[0], C[1], 'rx', label='Coil (projected on x-y)')
        ax.legend(loc='best')
        ax.set_title(title)
        ax.set_xlabel('x')
        ax.set_ylabel('y')
    axs[1, 1].quiver(xp[::4], yp[::4], BX[::4, ::4, Iz], BY[::4, ::4, Iz])

    plt.tight_layout()
    plt.show()

    return BX, BY, BZ, xp, yp, zp
