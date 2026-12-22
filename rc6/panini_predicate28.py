"""Tense and nominalization licenses, typed evidence; no factual commitment."""
from rc6.panini_primitives import result
from rc6.panini_clause28 import _licenses

def temporal(*,time,particle,not_today,perceived,context,expects_clause=None,recent=False,interrogative=False,later_muhurta=False):
    a=locals().copy()
    def o(r,v):return result('temporal',a,v,[r])
    if time=='past' and not_today is True:
        if context=='remembering':
            if particle=='yad':
                if expects_clause is True:return o('3.2.114',['lfw','ordinary_past'])
                if expects_clause is False:return o('3.2.113',['ordinary_past'])
            elif particle=='none':return o('3.2.112',['lfw'])
        if particle=='sma':
            if perceived is True:return o('3.2.119',['law'])
            if perceived is False:return o('3.2.118',['law'])
        if perceived is False and particle in ('ha','SaSvat'):return o('3.2.116',['laN','liw'])
        if perceived is False and context=='question' and recent is True:return o('3.2.117',['laN','liw'])
        if context=='answer':
            if particle=='nanu':return o('3.2.120',['law'])
            if particle in ('na','nu'):return o('3.2.121',['law','ordinary_past'])
        if particle=='purA':return o('3.2.122',['law','luN','ordinary_past'])
    if time=='future':
        if context=='ordinary':
            if particle in ('yAvat','purA'):return o('3.3.4',['law'])
            if particle in ('kadA','karhi'):return o('3.3.5',['law','ordinary_future'])
        if context=='wish_to_obtain' and interrogative is True:return o('3.3.6',['law','ordinary_future'])
        if context=='obtaining_wished_object':return o('3.3.7',['law','ordinary_future'])
        if context=='imperative_sense':
            if later_muhurta is True:return o('3.3.9',['law','liN','ordinary_future'])
            if later_muhurta is False:return o('3.3.8',['law','ordinary_future'])
    return result('temporal',a,None,[])
def participle(**f):
    return _licenses('participle',f,[
      ('3.2.125',{'lakara':'law','context':'vocative'},{'affixes':['Satf','SAnac']}),
      ('3.2.126',{'lakara':'law','context':('action_mark','action_cause')},{'affixes':['Satf','SAnac']})])
def _x(n,affixes,**f):return ('3.3.'+str(n),f,{'affixes':affixes})
TABLE=[
_x(11,['BAva_affix'],time='future',relation='purpose',denotation='bhava'),
_x(12,['aR'],time='future',relation='purpose',object_present=True),
_x(20,['GaY'],sense='measure_name',denotation='bhava'),
_x(82,['ap'],root='han',upapada=('ayas','vi','dru'),denotation='karana'),
_x(83,['ka','ap'],root='han',upapada='stamba',denotation='karana'),
('3.3.84',{'root':'han','prefix':'pari','denotation':'karana'},{'affixes':['ap'],'root_replacement':'Ga'}),
_x(110,['iY','Rvul'],gender='Stri',sense=('narrative_reply','question')),
_x(111,['Rvuc'],gender='Stri',sense=('turn','worthiness','debt','birth')),
_x(112,['ani'],gender='Stri',sense='curse',prefix='naY'),
_x(114,['kta'],gender='Napumsaka',denotation='bhava'),
_x(116,['lyuw'],gender='Napumsaka',denotation='bhava',object_present=True,body_pleasure=True),
_x(127,['Kal'],root=('BU','kf'),particle=('Izat','dus','su'),sense=('difficult','easy'),upapada_role=('karta','karman')),
_x(128,['yuc'],root_final='A',particle=('Izat','dus','su'),sense=('difficult','easy')),
_x(129,['yuc'],vedic=True,root_class='motion',particle=('Izat','dus','su'),sense=('difficult','easy'))]
def nominalize(**f):return _licenses('nominalize',f,TABLE)
# Listed lexical exceptions are generated only from their declared source
# root, prefix and sense. No general lexical rule inferred from them.
LEX=[
(68,'mad','pra','joy','pramada'),(68,'mad','sam','joy','sammada'),
(70,'glah','','dice_stake','glaha'),(74,'hve','A','watering_trough','AhAva'),
(79,'han','pra','porch',('praGaRa','praGARa')),(80,'han','ud','striking_block','udGana'),
(81,'han','apa','body_part','apaGana'),(85,'han','upa','support','upaGna'),
(86,'han','sam','group','saMGa'),(86,'han','ud','excellence','udGa'),
(87,'han','ni','evenly_measured','niGa'),
(124,'nI','A','net','AnAya')]
def lexical_nominal(*,root,prefix,sense):
    a=locals().copy()
    for n,r,p,m,s in LEX:
        if (root,prefix,sense)==(r,p,m):
            return result('lexical_nominal',a,{'forms':list(s) if isinstance(s,tuple) else [s],'lexical_exception':True},['3.3.'+str(n)])
    return result('lexical_nominal',a,None,[])
