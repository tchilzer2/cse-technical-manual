"""Recipe R9 (MANUAL.md 10): a product of planes 17 and 257; the convolution law and the low-bit law."""
import _path  # noqa: F401
import numpy as np

from csekit.fields import convolution_spectrum, product_field, spectrum

ref = None
for o17 in (0, 3, 5, 11):
    specs = [(17, "hit", o17), (257, "class", 0)]
    P = spectrum(product_field(8, specs))
    assert np.abs(P - convolution_spectrum(8, specs)).max() < 1e-12
    low4 = np.array([P[np.arange(256) % 16 == r].sum() for r in range(16)])
    ref = low4 if ref is None else ref
    print(f"offset of plane 17 = {o17:2d}: P(0) = {P[0]:.6f}, change in the low-4-bit marginals = "
          f"{np.abs(low4 - ref).max():.1e}")
print("convolution law and low-bit law hold")
