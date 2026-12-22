"""Bounded Vedic exceptions, deliberately not generalized from nipātana."""
from rc6.panini_primitives import result

def derive(*,root,stem,affix,corpus,preceding=None,person=None,number=None,pada=None):
    a=locals().copy()
    def out(r,v):return result('vedic_exception',a,v,[r])
    if corpus not in ('Vedic','Rgveda','Maitrayani_Srauta'):return result('vedic_exception',a,None,[])
    if affix=='kin' and (root,stem) in (('tF','tatF'),('gF','jagF'),('pF','papF')):
        # The first two attest ur without a preceding labial; pF attests both
        # ir and ur (including the base of papritamam). No extrapolation.
        endings=('ir','ur') if root=='pF' else ('ur',)
        return out('7.1.103',{'intermediates':[stem[:-1]+e for e in endings],'pending_affix':'kin','not_exhaustive':True})
    if root=='san' and stem=='san' and affix=='kvasu_accusative_singular_masculine' and preceding=='sanim' and corpus=='Maitrayani_Srauta':
        return out('7.2.69',{'surface':'sasanivAMsam','retain_reduplication':True,'it_augment':True})
    if corpus=='Rgveda' and affix=='kyac' and root is None and stem in ('kavi','aDvara','pftanA'):
        return out('7.4.39',{'intermediate_stem':stem[:-1],'pending_affix':'kyac'})
    if corpus in ('Vedic','Rgveda') and stem==root and number=='Eka':
        if (root,affix,person,pada)==('BU','yaN_luk+low','Prathama','Parasmaipada'):
            return out('7.4.65',{'surface':'boBUtu','block_guna':True})
        if (root,affix,person,pada)==('F','law','Madhyama','Parasmaipada'):
            return out('7.4.65',{'surface':'alarzi','irregular_abhyasa':True})
    return result('vedic_exception',a,None,[])
