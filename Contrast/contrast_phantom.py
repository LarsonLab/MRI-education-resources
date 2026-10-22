import numpy as np
import matplotlib.pyplot as plt
from scipy.special import j1


def jinc(x):
    """Fourier transform of a unit circle: J1(pi x) / (pi x), with jinc(0) = 1/2."""
    arg = np.pi * np.asarray(x, dtype=float) + np.finfo(float).eps
    return j1(arg) / arg


def ifft2c(d):
    """Centered 2D inverse FFT."""
    return np.fft.fftshift(np.fft.ifft2(np.fft.fftshift(d)))


def mrsignal_spoiled_gradient_echo(flip, TE, TR, M0, T1, T2):
    """Spoiled gradient echo signal. flip in radians; times in ms."""
    E1 = np.exp(-TR / T1)
    return M0 * np.sin(flip) * np.exp(-TE / T2) * (1 - E1) / (1 - E1 * np.cos(flip))


def contrast_phantom(flip=90 * np.pi / 180, TE=50, TR=500, N=256,
                     M0=(1, 1, 1), T1=(500, 500, 3000), T2=(20, 50, 100),
                     xc=(-.3, 0, .3), yc=(-.25, .25, -.25), plot=True):
    """Simulate circular regions with different M0/T1/T2 (spoiled GRE).

    Centers xc, yc are fractions of the FOV. Times in ms, flip in radians.
    Returns (image, kspace).
    """
    r_k = 1 / (N / 4)  # jinc scale; sets the circle size
    k = np.arange(-N // 2, N // 2) / N
    kx, ky = np.meshgrid(k, k)

    M = np.zeros((N, N), dtype=complex)
    for n in range(len(M0)):
        sig = mrsignal_spoiled_gradient_echo(flip, TE, TR, M0[n], T1[n], T2[n])
        M += (jinc(np.sqrt(kx**2 + ky**2) / r_k)
              * np.exp(1j * 2 * np.pi * (kx * xc[n] * N + ky * yc[n] * N)) * sig)

    m = ifft2c(M)
    if plot:
        plt.figure()
        plt.imshow(np.abs(m), cmap="gray")
        plt.axis("image")
        plt.axis("off")
    return m, M


if __name__ == "__main__":
    contrast_phantom()
    plt.show()
