"""Additional lexical, accent and atidesha operations; constrained non-exhaustive licenses."""
from rc6.panini_primitives import result
from rc6.panini_clause28 import _licenses
def derive(**facts):
    return _licenses('lexical_exception',facts,[
       ('3.3.93',dict(root_class='ghu',object_present=True,denotation='adhikarana',proper_name=True),dict(affixes=['ki'])),
       ('3.3.96',dict(register='mantra',root=('vfz','iz','pac','man','vid','BU','vI','rA'),gender='Stri',denotation='bhava'),dict(affixes=['ktin'],accent='udatta')),
       ('3.3.97',dict(register='mantra',word=('Uti','yUti','jUti','sAti','heti','kIrti'),gender='Stri'),dict(affix='ktin',accent='udatta')),
       ('3.3.100',dict(root='kf',gender='Stri',denotation='bhava'),dict(affixes=['Sa','kyap'],accent='udatta')),
       ('3.3.105',dict(root=('cinti','pUji','kaTi','kumbi','carc'),gender='Stri',denotation='bhava'),dict(affixes=['aN'])),
       ('3.3.108',dict(prefix='pra',root='Card',sense='disease_name',gender='Stri'),dict(affixes=['Rvul'],surface='pracCardikA',not_exhaustive=True)),
       ('3.3.109',dict(root='BaYj',object='SAla',sense='game_name',gender='Stri'),dict(affixes=['Rvul'],surface='SAlaBaYjikA')),
       ('3.3.113',dict(root='snA',affix='anIyar',denotation='karana',governor='cUrRa'),dict(surface='snAnIya',role='karana',not_exhaustive=True)),
       ('3.3.119',dict(root='car',object='go',denotation='adhikarana',gender='Pum',proper_name=True),dict(affixes=['Ga'],surface='gocara')),
       ('3.3.122',dict(root='i',prefix='aDi',denotation='adhikarana',gender='Pum',proper_name=True),dict(affixes=['GaY'],surface='aDyAya')),
       ('3.3.123',dict(root='aYc',prefix='ud',object='tEla',denotation='karana',gender='Pum'),dict(affixes=['GaY'],surface='tElodaNka')),
       ('3.3.130',dict(root='duh',particle='su',register='Vedic',sense='easy'),dict(affixes=['yuc'],surface='sudohana',not_exhaustive=True)),
       ('3.3.141',dict(time='past',relation='censure',particle='api',optative_ground=True,failed_action=True),dict(lakaras=['lfN','law'],not_exhaustive=True)),
       ('3.4.10',dict(root='yA',prefix='pra',register='Vedic',sense='infinitival'),dict(affixes=['kE'],surface='prayE')),
       ('3.4.11',dict(root='dfS',register='Vedic',sense='infinitival'),dict(affixes=['ke'],surface='dfSe')),
       ('3.4.15',dict(root='cakz',prefix='ava',register='Vedic',sense='gerundive'),dict(affixes=['eS'],surface='avacakze'))])
def imperative_endings(*,lakara,ending,pada):
    a=locals().copy()
    if lakara=='low' and pada=='Parasmaipada' and ending in ('tas','Tas','Ta'):
        return result('imperative_endings',a,{'ending':{'tas':'tAm','Tas':'tam','Ta':'ta'}[ending],'inherit_lan_ending':True,'past_augment':False},['3.4.85'])
    return result('imperative_endings',a,None,[])
