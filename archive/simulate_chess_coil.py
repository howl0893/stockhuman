import numpy as np
import magpylib as magpy
from scipy.constants import mu_0

# ==========================================
# 1. PHYSICAL & COIL PARAMETERS
# ==========================================
OUTER_R = 36.0e-3       # Overlaps adjacent square centers!
INNER_R = 4.0e-3
TRACE_W = 0.40e-3       # Wider trace -> low resistance, high current
CLEARANCE = 0.15e-3
COPPER_OZ = 2.0         # 2 oz copper -> 70 um thickness
COPPER_THICK = COPPER_OZ * 34.8e-6
LAYERS_PER_COIL = 2     # F.Cu + In1.Cu for primary; In2.Cu + B.Cu for overlap

CURRENT_A = 1.2         # ~2.8A pulse @ ~9V
Z_GAP = 2.2e-3          # Distance from top coil center to magnet center (1.5mm wood + 0.5mm felt + offsets)

# Piece & Magnet Specs (N52 8mm x 1mm disc)
MAG_DIAM = 12.0e-3      # 12mm x 3mm N52 disc (6.7x stronger dipole moment)
MAG_THICK = 3.0e-3
BR_TESLA = 1.48         # N52 remanence (~1.48 T)
MAG_VOL = np.pi * (MAG_DIAM / 2)**2 * MAG_THICK
MAG_DIPOLE_M = (BR_TESLA / mu_0) * MAG_VOL  # Magnetic dipole moment (A*m^2)

PIECE_MASS_KG = 0.035   # ~35g weighted Isle of Lewis wooden piece
MU_STATIC = 0.08        # PTFE glide pad on finished maple veneer

# ==========================================
# 2. BUILD SPIRAL COIL CURRENT PATH
# ==========================================
def build_spiral_coil(center_xy=(0.0, 0.0), z_offset=0.0, current=1.0, pts_per_turn=48):
    pitch = TRACE_W + CLEARANCE
    turns = int((OUTER_R - INNER_R) / pitch)
    total_steps = turns * pts_per_turn
    
    # Layer 1 (Outside -> Inside)
    t = np.linspace(0, turns, total_steps)
    r1 = OUTER_R - (OUTER_R - INNER_R) * (t / turns)
    theta1 = 2 * np.pi * t
    x1 = center_xy[0] + r1 * np.cos(theta1)
    y1 = center_xy[1] + r1 * np.sin(theta1)
    z1 = np.full_like(x1, z_offset)
    
    # Layer 2 (Inside -> Outside, same rotational current sense)
    r2 = INNER_R + (OUTER_R - INNER_R) * (t / turns)
    theta2 = theta1[-1] + 2 * np.pi * t
    x2 = center_xy[0] + r2 * np.cos(theta2)
    y2 = center_xy[1] + r2 * np.sin(theta2)
    z2 = np.full_like(x2, z_offset - 0.2e-3) # 0.2mm prepreg separation
    
    vertices = np.vstack([
        np.column_stack([x1, y1, z1]),
        np.column_stack([x2, y2, z2])
    ])
    
    # Compute total trace length & DC resistance (20C copper rho = 1.68e-8 ohm*m)
    segs = np.diff(vertices, axis=0)
    total_len = np.sum(np.linalg.norm(segs, axis=1))
    area = TRACE_W * COPPER_THICK
    resistance_ohm = 1.68e-8 * total_len / area
    
    coil = magpy.current.Polyline(current=current, vertices=vertices)
    return coil, turns, total_len, resistance_ohm

# ==========================================
# 3. COMPUTE MAGNETIC FORCE F = grad(m . B)
# ==========================================
def compute_force_on_magnet(coil_collection, pos_xyz, delta=1e-5):
    """Numerical gradient of U = -m . B -> F = grad(m_z * B_z) for axially magnetized disc."""
    x, y, z = pos_xyz
    pts = np.array([
        [x + delta, y, z], [x - delta, y, z],
        [x, y + delta, z], [x, y - delta, z],
        [x, y, z + delta], [x, y, z - delta],
    ])
    B = coil_collection.getB(pts) # Shape (6, 3) in Tesla
    dBz_dx = (B[0, 2] - B[1, 2]) / (2 * delta)
    dBz_dy = (B[2, 2] - B[3, 2]) / (2 * delta)
    dBz_dz = (B[4, 2] - B[5, 2]) / (2 * delta)
    
    Fx = MAG_DIPOLE_M * dBz_dx
    Fy = MAG_DIPOLE_M * dBz_dy
    Fz = MAG_DIPOLE_M * dBz_dz
    return np.array([Fx, Fy, Fz])

# ==========================================
# 4. RUN SWEEP: PIECE PULLED FROM A1 -> CORNER COIL
# ==========================================
if __name__ == "__main__":
    # Primary coil at (0,0), Diagonal intersection coil at (25mm, 25mm) -> distance = 35.35mm
    coil_a1, turns, length_m, R_ohm = build_spiral_coil(center_xy=(0.0, 0.0), current=-0.5 * CURRENT_A) # Gentle repel
    coil_diag, _, _, _ = build_spiral_coil(center_xy=(0.025, 0.025), current=CURRENT_A)               # Attract
    system = magpy.Collection(coil_a1, coil_diag)

    power_w = (CURRENT_A**2) * R_ohm
    print(f"--- Coil Electrical & Thermal Baseline ({LAYERS_PER_COIL}-Layer, {COPPER_OZ}oz Cu) ---")
    print(f"Turns/layer: {turns} | Total trace length: {length_m:.2f} m | DC Resistance: {R_ohm:.2f} Ohms")
    print(f"At {CURRENT_A:.1f}A pulse: Voltage = {CURRENT_A*R_ohm:.2f}V | Instantaneous Power = {power_w:.2f}W\n")

    print("--- Lateral Pull Force vs. Static Friction Along Diagonal Path ---")
    for frac in np.linspace(0.05, 0.95, 10):
        px = 0.025 * frac
        py = 0.025 * frac
        F = compute_force_on_magnet(system, (px, py, Z_GAP))
        F_lat = np.hypot(F[0], F[1])
        # Normal force = Gravity - Magnetic pull (Fz is negative when attracting downward)
        F_normal = max(0.0, PIECE_MASS_KG * 9.81 - F[2])
        F_friction = MU_STATIC * F_normal
        status = "SLIDES" if F_lat > F_friction else "STUCK"
        print(f"Pos ({px*1e3:4.1f}, {py*1e3:4.1f})mm | F_lat: {F_lat*1e3:5.2f} mN | F_fric: {F_friction*1e3:5.2f} mN -> {status}")