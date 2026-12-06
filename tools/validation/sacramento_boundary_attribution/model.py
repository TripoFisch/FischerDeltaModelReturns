"""Control-volume cuts and diagnostic error signatures, never fitted corrections."""
import math

# Nodes are accounting compartments, not instantaneous-routing assumptions.
EDGES = {
    '11390500': ('outside', 'sac_upper'),
    'feather_below_yuba': ('outside', 'feather_lower'),
    'bear': ('outside', 'bear_lower'),
    'bear_mouth': ('bear_lower', 'feather_lower'),
    'feather_mouth': ('feather_lower', 'sac_upper'),
    'CDR': ('outside', 'colusa_lower'),
    'RCS': ('colusa_lower', 'outside'),
    'KLG': ('colusa_lower', 'sac_upper'),
    'BSL': ('outside', 'sutter_lower'),
    'sacramento_slough': ('sutter_lower', 'sac_upper'),
    'sutter_feather_exchange': ('sutter_lower', 'feather_lower'),
    'FWB': ('sac_upper', 'outside'),
    '11425500': ('sac_upper', 'sac_lower'),
    'american': ('outside', 'sac_lower'),
    '11447650': ('sac_lower', 'outside'),
    'Tisdale_unknown': ('outside', 'sutter_lower'),
    'Cross_Canal_unknown': ('outside', 'sac_upper'),
    'lower_Bear_laterals_unknown': ('outside', 'bear_lower'),
    'Colusa_laterals_unknown': ('outside', 'colusa_lower'),
    'lower_Feather_withdrawals_unknown': ('feather_lower', 'outside'),
    # A transfer from the included river to included Colusa is internal.
    'internal_Sac_Colusa_transfer_unknown': ('sac_upper', 'colusa_lower'),
}
UPPER=frozenset(('sac_upper','feather_lower','bear_lower','colusa_lower','sutter_lower'))
LOWER=frozenset(('sac_lower',))
CUTS={'wilkins_verona':UPPER,'verona_freeport':LOWER,'wilkins_freeport':UPPER|LOWER}
MEASURED=('11390500','feather_below_yuba','bear','CDR','RCS','FWB','BSL','11425500','american','11447650')

def coefficient(edge, nodes):
    """Inflow minus outflow; a signed reverse flow needs no edge reversal."""
    a,b=edge
    return int(b in nodes)-int(a in nodes)

def cut(nodes,edges=EDGES):
    if 'outside' in nodes:raise ValueError('Outside cannot be included')
    return {k:coefficient(e,nodes) for k,e in edges.items() if coefficient(e,nodes)}

def measured_residual(volumes,nodes):
    if set(MEASURED)-set(volumes):raise ValueError('Missing measured boundary')
    if any(not math.isfinite(volumes[k]) for k in MEASURED):raise ValueError('Nonfinite boundary')
    return math.fsum(coefficient(EDGES[k],nodes)*volumes[k] for k in MEASURED)

def verify_observation_cut(observed,nodes,physical_ids=None):
    """Fail duplicate aliases and internal edges masquerading as external inputs."""
    if len(observed)!=len(set(observed)):raise ValueError('Duplicate observation')
    identities=[(physical_ids or {}).get(k,k) for k in observed]
    if len(set(identities))!=len(identities):raise ValueError('Duplicate physical gauge')
    for key in observed:
        if key not in EDGES or not coefficient(EDGES[key],nodes):raise ValueError('Not an exterior boundary: '+key)

def required_change(residual, source, observed_volume, absolute_volume, seconds):
    """Algebraic requirement only. Never returns a corrected time series."""
    if source not in EDGES or seconds<=0 or not math.isfinite(seconds):raise ValueError('Bad source/support')
    if not all(math.isfinite(x) for x in (*residual.values(),observed_volume,absolute_volume)):raise ValueError('Nonfinite requirement')
    if absolute_volume+1e-6<abs(observed_volume):raise ValueError('Invalid absolute exposure')
    signs={r:coefficient(EDGES[source],nodes) for r,nodes in CUTS.items()}
    if not signs['wilkins_verona']:raise ValueError('Source cannot change upper residual')
    delta=-residual['wilkins_verona']/signs['wilkins_verona']
    after={r:residual[r]+signs[r]*delta for r in CUTS}
    return {'signature':signs,'required_source_change_m3':delta,'required_source_change_m3s':delta/seconds,
            'required_change_over_signed_volume':delta/observed_volume if observed_volume else None,
            'required_change_over_absolute_volume':delta/absolute_volume if absolute_volume else None,
            'implied_source_mean_m3s':(observed_volume+delta)/seconds,
            'diagnostic_residual_after_requirement_m3s':{r:v/seconds for r,v in after.items()},
            'lower_absolute_harm_m3s':(abs(after['verona_freeport'])-abs(residual['verona_freeport']))/seconds,
            'applied':False}

def shared_internal_test(upper,lower,seconds):
    """An internal gauge cancels exactly from the exterior equation."""
    if not all(math.isfinite(x) for x in (upper,lower,seconds)) or seconds<=0:raise ValueError('Invalid support')
    return {'verona_change_to_close_upper_m3':upper,'verona_change_to_close_lower_m3':-lower,
            'requirements_disagree_by_m3':upper+lower,'invariant_exterior_residual_m3s':(upper+lower)/seconds,
            'can_close_both_algebraically':abs(upper+lower)<=1e-5,
            'lower_if_upper_requirement_applied_m3s':(upper+lower)/seconds,
            'any_internal_change_max_absolute_reach_residual_lower_bound_m3s':abs(upper+lower)/(2*seconds),
            'meaning':'Necessary algebraic compatibility only; no calibration or gauge change applied.'}
