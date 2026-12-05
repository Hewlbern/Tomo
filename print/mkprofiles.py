#!/usr/bin/env python3
"""Process + filament profiles for the Tomo (Folitomo) kit on P1S 'megaman'. Based on Bambu system presets."""
import json, copy, sys
sys.path.insert(0,'/workspace/deku-print-v330')
from resolve_profiles import resolve
PR='/workspace/tomo_print_kit/profiles/'
def save(d):
    fn=PR+d['name']+'.json'; json.dump(d,open(fn,'w'),indent=1); return fn
base=resolve('process','0.20mm Standard @BBL X1C')
def proc(name, **kw):
    d=copy.deepcopy(base); d.update(name=name, print_settings_id=name, inherits=base['name'], **{'from':'User'})
    d.update(curr_bed_type='Textured PEI Plate', enable_prime_tower='0', seam_position='aligned',
             support_type='tree(auto)', support_threshold_angle='35', support_on_build_plate_only='0',
             tree_support_branch_diameter='5', support_top_z_distance='0.2', support_bottom_z_distance='0.2',
             support_object_xy_distance='0.4', support_interface_top_layers='2',
             brim_type='outer_only', brim_width='5', brim_object_gap='0.15', elefant_foot_compensation='0.15')
    d.update(**kw); save(d); return d
# Mechanism / structural PETG HF: strong, 4 walls, 25% gyroid, tree supports where needed
proc('Tomo mech PETG-HF 0.20 4w 25gyroid tree35', wall_loops='4', sparse_infill_density='25%', sparse_infill_pattern='gyroid',
     top_shell_layers='5', bottom_shell_layers='4', enable_support='1')
# Same structural settings for the all-Matte-PLA build (Mike, 2 Dec): PLA filament profile supplies normal PLA cooling
proc('Tomo mech PLA-Matte 0.20 4w 25gyroid tree35', wall_loops='4', sparse_infill_density='25%', sparse_infill_pattern='gyroid',
     top_shell_layers='5', bottom_shell_layers='4', enable_support='1')
# Coupon: same as mech, so the fit test is representative
# Cosmetic shells, matte PLA: light profile (weight budget assumed 1 perimeter/face + 10%); 2 walls on a 2.4 mm wall ~ 1.8 mm of perimeter
proc('Tomo shell PLA-Matte 0.20 1w 10gyroid tree35', wall_loops='1', sparse_infill_density='10%', sparse_infill_pattern='gyroid',
     top_shell_layers='2', bottom_shell_layers='2', enable_support='1')
# TPU paw sleeves (1.5 mm walls): external spool, slow, no brim needed? keep 3 mm brim for tiny footprint
proc('Tomo pad TPU95A 0.20 3w 100 nosup', wall_loops='3', sparse_infill_density='100%', sparse_infill_pattern='zig-zag',
     enable_support='0', brim_width='3', initial_layer_speed=['20','20'], initial_layer_infill_speed=['25','25'])
def fil(sysname, name, colour, **kw):
    f=resolve('filament',sysname); g=copy.deepcopy(f)
    g.update(name=name, inherits=f['name'], filament_settings_id=[name], filament_colour=[colour], **{'from':'User'})
    g['compatible_printers']=['Bambu Lab P1S 0.4 nozzle']; g.update(**kw); save(g); return g
# P5 head-seam fix: same structural settings as the P1/P2 PLA plates, plus detect_thin_wall so
# any leftover thin land still toolpaths; filament is Bambu PLA Basic (green, AMS A3)
proc('Tomo shell PLA-Basic 0.20 4w 25gyroid tree35', wall_loops='4', sparse_infill_density='25%', sparse_infill_pattern='gyroid',
     top_shell_layers='5', bottom_shell_layers='4', enable_support='1', detect_thin_wall='1')
# P4 torso surface-finish fix (5 Dec): printed seam-down / dome-up so the visible outer skin is
# self-supporting; supports only from the build plate (they land on the plate or the hidden inner face),
# 3 interface layers at 0.2 mm top Z gap, finer 0.16 mm layers on the curves, outer wall slowed to
# 120 mm/s with overhang slowdown, seam pushed to the back (hidden edge), 5 mm outer brim.
proc('Tomo shell PLA-Basic 0.16 4w 25gyroid bp-tree35', layer_height='0.16', initial_layer_print_height='0.2',
     wall_loops='4', sparse_infill_density='25%', sparse_infill_pattern='gyroid', top_shell_layers='6', bottom_shell_layers='5',
     enable_support='1', detect_thin_wall='1', support_on_build_plate_only='1', support_interface_top_layers='3',
     support_top_z_distance='0.2', seam_position='back', outer_wall_speed=['120','120'], enable_overhang_speed=['1','1'] if isinstance(base.get('enable_overhang_speed'),list) else '1')
fil('Bambu PETG HF @BBL P1S 0.4 nozzle','Tomo Bambu PETG HF','#3A3A3A')
fil('Bambu PLA Matte @BBL P1S 0.4 nozzle','Tomo Bambu PLA Matte','#6FA84A')
fil('Bambu PLA Basic @BBL P1S 0.4 nozzle','Tomo Bambu PLA Basic','#00AE42')
t=fil('Bambu TPU 95A HF @BBL P1S','Tomo Bambu TPU 95A HF (ext spool)','#C9B79C')
t['filament_max_volumetric_speed']=['6']*len(t['filament_max_volumetric_speed']); save(t)
print('ok')
