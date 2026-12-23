"""CERT70 bounded source conditions, trace requirements and explicit unresolved controls."""
CASES=[]
def req(mode,expression=None,**kw):
    return dict(mode=mode,**({'expression':expression} if expression else {}),**kw)
def add(id,group,request,forms,source,*,paths=None,hold=None,status='derived'):
    CASES.append(dict(id=id,groups=[group] if isinstance(group,str) else group,
                      request=request,expected=forms,status=status,sources=source,
                      paths=paths or {},hold_reason=hold))
def kr(root,gana,affix,prefix=''):
    return req('krdanta',f'(kft (:DAtu ({root} {gana})'+(f' (upasarga {prefix})' if prefix else '')+f') {affix})')
def tin(root,gana,la,person='Prathama',number='Eka',prefix='',prayoga='kartari',**kw):
    return req('tinanta',f'(tiN (:DAtu ({root} {gana})'+(f' (upasarga {prefix})' if prefix else '')+f') ({la} {prayoga} {person} {number}))',**kw)
def trace(requires=(),forbids=(),precedes=()):
    return dict(requires=list(requires),forbids=list(forbids),precedes=list(precedes))
# 2.1.6: optional neuter -an compound ending and two explicit source controls.
for first,base,forms in [('sa','brahman',['sabrahma','sabrahmam']),('prati','carman',['praticarma','praticarmam']),('upa','carman',['upacarma','upacarmam'])]:
    add('neuter_'+first,'2.1.6',req('samasa',f'(samAsa avyayIBAva (:avyaya {first}) (:sup (:prAtipadika {base}) napuMsaka praTamA eka))'),forms,['2.1.6','5.4.109'],paths={forms[0]:trace(forbids=['5.4.109']),forms[1]:trace(['5.4.109'])})
# 3.4.96: optional leṭ e->ai and optional ghū deletion, independently crossed.
add('vedic_dha','3.4.96',tin(r'quDA\Y','juhotyAdi','Let','Madhyama',chandasi=True,dhatu_pada='Atmanepada'),
 ['daDase','daDasE','daDAse','daDAsE'],['3.4.96','7.3.70'],
 paths={'daDase':trace(['7.3.70'],['3.4.96']),'daDasE':trace(['7.3.70','3.4.96']),
 'daDAse':trace(forbids=['7.3.70','3.4.96']),'daDAsE':trace(['3.4.96'],['7.3.70'])})
# 6.1.109: explicit vocative and optional pragṛhya vs av then late lopa.
for base,stem in [('vAyu','vAy'),('BAnu','BAn')]:
    add('vocative_'+base,'6.1.109',req('vakya',f'(vAkya (:sup (:prAtipadika {base}) puM samboDanam eka) (:avyaya iti))'),
        [stem+'oiti',stem+'aiti',stem+'aviti'],['6.1.109','1.1.16','6.1.125','6.1.78','8.3.19'],
        paths={stem+'oiti':trace(['1.1.16','6.1.125'],['6.1.109'],[('1.1.16','6.1.125')]),
               stem+'aiti':trace(['6.1.78','8.3.19'],['6.1.109'],[('6.1.78','8.3.19')]),
               stem+'aviti':trace(['6.1.78'],['6.1.109','8.3.19'])})
# 6.4.11: explicit Uṇādi, not the homonymous base Kṛt affix.
add('ap_neuter_compound','6.4.11',req('subanta',r'(sup (:samAsa bahuvrIhi (:sup (:prAtipadika bahu) puM praTamA bahu) (:sup (:kft (:DAtu (A\px~ svAdi)) uRAdi:kvip) puM praTamA bahu)) napuMsaka praTamA bahu)'),
 ['bahvAmpi','bahvapkAni'],['6.4.11','5.4.154','5.4.74'],
 paths={'bahvAmpi':trace(['6.4.11'],['5.4.154']),'bahvapkAni':trace(['5.4.154'],['6.4.11'])})
add('ap_simple_plural','6.4.11',req('subanta','(sup (:prAtipadika ap) strI praTamA bahu)'),['ApaH'],['6.4.11'],paths={'ApaH':trace(['6.4.11'])})
# 6.4.149: exact feminine output, previously only tested by membership.
for base,form in [('matsya','matsI'),('sUrya','sUrI')]:
    add('feminine_'+base,'6.4.149',req('stri',f'(strI (:prAtipadika {base}))'),[form],['6.4.149'],paths={form:trace(['6.4.149'])})
# 6.4.62: distinguish actual branch evidence from unresolved semantic choice.
for la,number,forms in [
 ('Lrt','Eka',['SAmizyate','Samizyate','Samayizyate','SAmayizyate']),
 ('Lrn','Eka',['aSAmizyata','aSamizyata','aSamayizyata','aSAmayizyata']),
 ('Lun','Dvi',['aSAmizAtAm','aSamizAtAm','aSamayizAtAm','aSAmayizAtAm']),
 ('AshirLin','Eka',['SAmizIzwa','SamizIzwa','SamayizIzwa','SAmayizIzwa']),
 ('Lut','Eka',['SAmitA','SamitA','SamayitA','SAmayitA'])]:
    add('cinvat_'+la,'6.4.62',req('tinanta',f'(tiN (:DAtu (Samo~ BvAdi) (sanAdi Ric)) ({la} karmaRi Prathama {number}))',dhatu_pada='Atmanepada'),forms,
        ['6.4.62','6.4.92','6.4.93','DP.01.0938'],
        paths={forms[0]:trace(['6.4.62','6.4.51','01.0938']),forms[1]:trace(['6.4.62','6.4.51','6.4.92']),forms[2]:trace(['6.4.92'],['6.4.62']),forms[3]:trace(['01.0938'],['6.4.62'])},
        hold='Unspecified sense branches on the Dhatupatha darshana qualifier; no typed meaning establishes all four as one resolved interpretation.')
# 7.2.53: worship vs motion union, with non-apadana rule trace in the latter.
for affix,worship,motion in [('kta','aYcita',['akna','akta']),('ktvA','aYcitvA',['aYcitvA','aktvA']),('ktavatu','aYcitavat',['aknavat','aktavat'])]:
    a=kr('ancu~','BvAdi',affix)
    add('worship_'+affix,'7.2.53',dict(a,scl_context='anc_worship'),[worship],['7.2.53','6.4.30'],paths={worship:trace(['7.2.53'])})
    add('motion_'+affix,'7.2.53',dict(a,scl_context='anc_motion'),motion,['7.2.53','7.2.56','7.2.15','8.2.48'],
        paths={motion[0]:trace(['8.2.48'] if affix!='ktvA' else ['7.2.35'],['7.2.53']),motion[1]:trace(['7.2.56'] if affix=='ktvA' else ['7.2.15'],['7.2.53'])})
# 8.2.33: 7.2.45 explicitly attests all extra iṭ branches.
for root,prefix,forms in [(r'dru\ha~','',['drogDf','droQf','drohitf']),(r'mu\ha~','ud',['unmogDf','unmoQf','unmohitf']),(r'zRu\ha~','ud',['utsnogDf','utsnoQf','utsnohitf']),(r'zRi\ha~','',['snegDf','sneQf','snehitf'])]:
    add('radha_'+root,'8.2.33',kr(root,'divAdi','tfc',prefix),forms,['8.2.33','7.2.45'],
        paths={forms[0]:trace(['8.2.33']),forms[1]:trace(['8.2.31'],['8.2.33']),forms[2]:trace(['7.2.45'],['8.2.33'])})
# 8.2.36: alternate rules repeat in each of the three suffix families.
for root,gana,stem1,stem2,extra,rule in [(r'o~vrascU~','tudAdi','vrazw','vraScit','7.2.35','7.2.44'),(r'Bra\sja~^','tudAdi','Brazw','Barzw','6.4.47','8.2.36'),('mfjU~','adAdi','mArzw','mArjit','7.2.35','7.2.44')]:
    for affix,end in [('tfc','f'),('tumun','um'),('tavya','avya')]:
        f1=stem1+end;f2=stem2+end
        add('flush_'+root+'_'+affix,'8.2.36',kr(root,gana,affix),[f1,f2],['8.2.36','7.2.44','7.2.35','6.4.47','7.2.114'],
            paths={f1:trace(['8.2.36']),f2:trace([extra],([] if extra=='6.4.47' else ['8.2.36']))})
# 8.2.37: aorist suffix deletion and optional retroflexion.
add('guh_aorist','8.2.37',tin('guhU~^','BvAdi','Lun','Madhyama','Bahu','ni',dhatu_pada='Atmanepada'),
    ['nyaGUQvam','nyaGukzaDvam','nyagUhiDvam','nyagUhiQvam'],['8.2.37','7.2.44','7.3.73','8.2.41','8.3.79'],
    paths={'nyaGUQvam':trace(['7.3.73','8.2.37']),'nyaGukzaDvam':trace(['8.2.37','8.2.41'],['7.3.73']),'nyagUhiDvam':trace(['7.2.35'],['8.2.37','8.3.79']),'nyagUhiQvam':trace(['7.2.35','8.3.79'],['8.2.37'])})
add('duh_aorist','8.2.37',tin(r'du\ha~^','adAdi','Lun','Madhyama','Bahu',dhatu_pada='Atmanepada'),['aDugDvam','aDukzaDvam'],['8.2.37','7.3.73','8.3.59','8.4.53'],
    paths={'aDugDvam':trace(['7.3.73','8.2.37','8.4.53']),'aDukzaDvam':trace(['8.2.37','8.3.59'],['7.3.73'])})
# 8.2.47: explicitly typed source form vs unscoped legacy result.
sh=kr(r'SyE\N','BvAdi','kta','prati')
add('shyai_noncontact','8.2.47',dict(sh,scl_context='shyai_non_contact'),['pratiSIna'],['6.1.25','8.2.47'],paths={'pratiSIna':trace(['6.1.25','8.2.47'],precedes=[('6.1.25','8.2.47')])})
add('shyai_contact','8.2.47',dict(sh,scl_context='shyai_contact'),['pratiSIta'],['6.1.25','8.2.47'],paths={'pratiSIta':trace(['6.1.25'],['8.2.47'])})
add('shyai_unspecified','8.2.47',sh,['pratiSIna','pratiSIta'],['6.1.25','8.2.47'],hold='Source 6.1.25 licenses samprasarana for prati before nishtha even outside contact; expected pair is a diagnostic union, not scholarly certification.')
# 8.2.58: exact typed outputs; unscoped response is not normalized to those outputs.
vid=kr(r'vi\dx~^','tudAdi','kta')
add('vid_ordinary','8.2.58',dict(vid,scl_context='vitta_ordinary_gain'),['vinna'],['8.2.58','7.2.15'],paths={'vinna':trace(['7.2.15','8.2.58','8.2.42'])})
add('vid_wealth','8.2.58',dict(vid,scl_context='vitta_wealth_or_recognition'),['vitta'],['8.2.58'],paths={'vitta':trace(['8.2.58'])})
add('vid_unspecified','8.2.58',vid,['vinna','vitta'],['8.2.58','7.2.35','7.2.10'],hold='Source distinguishes ordinary gain vs wealth/recognition; legacy alternative vidita has a general iṭ trace but exact semantic applicability unresolved.')
# 8.4.63: exact cited example set vs generated profile. Do not discard third form.
for left,aspirated,palatal,dental in [('agnicit','agnicicCete','agnicicSete','agnicitSete'),('somasut','somasucCete','somasucSete','somasutSete')]:
    groups=['8.4.63','cert59_review_8_4_63_attested_membership']
    add('sha_legacy_'+left,groups,req('sandhi',words=[left,'Sete']),[aspirated,palatal],['8.4.40','8.4.63'],paths={aspirated:trace(['8.4.40','8.4.63']),palatal:trace(['8.4.40'],['8.4.63'])},hold='Legacy profile is preserved; it does not reproduce dental variant in commentary.')
    add('sha_source_examples_'+left,groups,req('sandhi',words=[left,'Sete'],scl_context='kasika_dental_sha_variants'),[aspirated,dental],['8.4.40','8.4.63'],paths={aspirated:trace(['8.4.40','8.4.63']),dental:trace(forbids=['8.4.40','8.4.63'])},hold='Exact cited example comparison: the third palatal nonaspirated branch is derivable by optional decline after 8.4.40 but not listed by the cited commentary; not proven invalid.')
