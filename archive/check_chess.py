"""Run with python3 check_chess.py /path/to/simulate_chess_coil.py
Requires NumPy, SciPy and Magpylib 6 (tested with 6.3.0).
Static estimates only. No nearby pieces, leads, tilt, eddy currents or dynamics.
"""
import sys
from pathlib import Path
import importlib.util
import numpy as np
import magpylib as magpy

def load_model(filename):
    spec = importlib.util.spec_from_file_location("board", filename)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    return model

def force_per_amp(model, origin, positions, resolution):
    # Equal and opposite force on the magnet from the closed winding.
    # Integrate -I dl cross B_magnet at segment midpoints. External leads
    # assumed paired. Close the two outer terminals with a short vertical.
    coil, turns, length, resistance = model.build_spiral_coil(
        origin[:2], origin[2], pts_per_turn=resolution)
    vertices = np.vstack([coil.vertices, coil.vertices[0]])
    dl = np.diff(vertices, axis=0)
    mid = vertices[:-1] + dl / 2
    disc = magpy.magnet.Cylinder(polarization=(0, 0, model.BR_TESLA),
        dimension=(model.MAG_DIAM, model.MAG_THICK))
    return np.array([-np.cross(dl, disc.getB(mid-p)).sum(axis=0) for p in positions])

def report(model, dx, dy, depth_a, depth_b, face_gap, resolution=96):
    target = np.array([dx,dy,0.])*1e-3
    direction = target/np.linalg.norm(target)
    fractions = np.linspace(0,1,101)
    positions = fractions[:,None]*target + [0,0,face_gap*1e-3+model.MAG_THICK/2]
    a = force_per_amp(model, [0,0,-depth_a*1e-3], positions, resolution)
    b = force_per_amp(model, target-[0,0,depth_b*1e-3], positions, resolution)
    print(f'\nOffset {dx},{dy} mm, pair depths {depth_a},{depth_b} mm, face gap {face_gap} mm, {resolution} points/turn')
    for reverse in [0.5,0.85]:
        force = (b-reverse*a)*model.CURRENT_A*1000
        forward = force@direction
        sideways = force@np.array([-direction[1],direction[0],0])
        normal = model.PIECE_MASS_KG*9810-force[:,2]
        print(f'Reverse fraction {reverse}, mN. Maximum absolute transverse force {max(abs(sideways)):.2f}')
        print('  %   forward  upward   normal  static(.08) static(.12)')
        for i in [0,1,5,10,25,50,75,90,95,99,100]:
            print(f'{i:3d} {forward[i]:9.2f} {force[i,2]:7.2f} {normal[i]:8.2f} {normal[i]*.08:10.2f} {normal[i]*.12:10.2f}')
        if min(normal)<=0:
            print('Contact lost. Friction comparison invalid.')
        print('Minimum forward/friction through 90% at mu=.12:',round(min(forward[:91]/(.12*normal[:91])),2))

if __name__=='__main__':
    m = load_model(Path(sys.argv[1]))
    for frac in [0,.95,1]:
        system = magpy.Collection(m.build_spiral_coil(current=-.6)[0],
            m.build_spiral_coil((.025,.025),current=1.2)[0])
        f = m.compute_force_on_magnet(system,(.025*frac,.025*frac,m.Z_GAP))*1000
        print('Original model, fraction, signed forward mN, friction mN:',frac, sum(f[:2])/np.sqrt(2),.08*(343.35-f[2]))
    for depths in [(0,1.3),(1.3,0)]:
        report(m,25,25,*depths,2.2)
    report(m,50,0,0,1.3,2.2)
    report(m,25,25,0,1.3,2.2,192)
    print('Parked piece at (50,0) mm. Coil forces in mN at specified currents, excluding magnet interactions')
    parked = np.array([[.05,0,.0037]])
    for origin,current in [((0,0,0),-1.02), ((.025,.025,-.0013),1.2)]:
        print(origin, force_per_amp(m,origin,parked,192)*current*1000)
    for distance in [.05,.025*np.sqrt(2)]:
        print('Approximate pair repulsion, distance mm, mN:',distance*1000,3e-7*m.MAG_DIPOLE_M**2/distance**4*1000)
    for radius in [35,34]:
        m.OUTER_R=radius/1000
        print('Outer centerline radius mm',radius)
        report(m,25,25,0,1.3,2.2)
        report(m,25,0,0,1.3,2.2)
