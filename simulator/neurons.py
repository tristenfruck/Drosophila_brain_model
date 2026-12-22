"""Which neurons are the senses and behaviour outputs, and what they are called."""
from brain import MN9, cell_types, notebook_groups

LABELS = {'sugar': 'sugar taste', 'bitter': 'bitter taste', 'water': 'water taste', 'ir94e': 'Ir94e taste', 'touch': 'antenna touch'}


def groups():
    lists, single = notebook_groups()
    senses = {'sugar': lists['neu_sugar'], 'bitter': lists['neu_bitter'], 'water': lists['neu_water'],
              'ir94e': lists['neu_ir94e'], 'touch': lists['neu_JON_CE'] + lists['neu_JON_F'] + lists['neu_JON_D_m']}
    names = {int(f): str(kind) for kind, ids in cell_types().items() for f in ids}
    for key, ids in senses.items():
        for j, f in enumerate(ids): names[f] = f'{LABELS[key]} {j + 1}'
    names.update({MN9[0]: 'MN9 feeding motor', MN9[1]: 'MN9 feeding motor (other side)',
                  single['id_DN1_1']: 'aDN1 grooming command', single['id_DN2_l']: 'aDN2 grooming command',
                  single['id_aBN1']: 'aBN1 grooming'})
    return senses, names, MN9, [single['id_DN1_1'], single['id_DN2_l']]


def collect(brain):
    senses, names, feed, groom = groups(); at = lambda ids: [brain.index[f] for f in ids]
    return {'senses': {k: at(v) for k, v in senses.items()}, 'names': {str(k): v for k, v in names.items()},
            'feed': at(feed), 'groom': at(groom)}
