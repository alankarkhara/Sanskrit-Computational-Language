import os,json,unittest
from rc6.panini_pada27 import pada,vedic_morphology,collective_number
from rc6.panini_primitives import derive
class Cert27Pada(unittest.TestCase):
 def test_pada(self):
    rows=[
    (14,'kf',dict(reciprocal=True),'Atmanepada'),(15,'kf',dict(reciprocal=True,motion=True),'exclude_reciprocal_license'),(16,'kf',dict(reciprocal=True,reciprocal_word=True),'exclude_reciprocal_license'),
    (32,'kf',dict(sense='serve'),'Atmanepada'),(35,'kf',dict(prefix='vi',transitive=False),'Atmanepada'),(36,'nI',dict(sense='pay_debt'),'Atmanepada'),(37,'nI',dict(sense='nonphysical_object_resides_in_agent'),'Atmanepada'),(38,'kram',dict(sense='unhindered_progress'),'Atmanepada'),(45,'jYA',dict(transitive=False),'Atmanepada'),(48,'vad',dict(sense='joint_articulate_speech'),'Atmanepada'),(49,'vad',dict(prefix='anu',transitive=False,sense='joint_speech'),'Atmanepada'),(50,'vad',dict(sense='cross_purpose_speech'),['Atmanepada','Parasmaipada']),
    (62,'kf',dict(construction='san',base_pada='Atmanepada'),'Atmanepada'),(63,'kf',dict(construction='am_kr',base_pada='Parasmaipada'),'Parasmaipada'),(67,'kf',dict(causative=True,sense='object_becomes_agent'),'Atmanepada'),(69,'gfD',dict(causative=True,sense='deceive'),'Atmanepada'),(70,'lI',dict(causative=True,sense='honor'),'Atmanepada'),(71,'kf',dict(causative=True,prefix='miTyA',sense='repeated_wrong_pronunciation'),'Atmanepada'),(73,'vad',dict(prefix='apa',benefit='agent'),'Atmanepada'),(77,'kf',dict(benefit='explicit_upapada_agent'),['Atmanepada','Parasmaipada']),(84,'ram',dict(prefix='upa',transitive=True),'Parasmaipada'),(87,'gam',dict(causative=True,sense='cause_swallow_or_move'),'Parasmaipada'),(88,'has',dict(causative=True,transitive=False,conscious=True),'Parasmaipada'),(89,'vad',dict(causative=True,transitive=False,conscious=True),'exclude_intransitive_causative_parasmaipada')]
    W=[]
    for n,root,args,val in rows:
        r=pada(root,**args);self.assertEqual(r['value'],val if isinstance(val,list) else [val]);self.assertEqual(r['trace'][0]['rule_id'],'1.3.'+str(n))
        neg=pada(root,**args,prayoga='Karmani');self.assertEqual(neg['status'],'unsupported')
        W.append(dict(report=r,negative=neg))
    self.assertEqual(pada('kf',reciprocal=True,injury=True)['value'],['exclude_reciprocal_license'])
    rows=[
    ('7.1.51','aSva',dict(affix='kyac',sense='sexual_desire'),dict(intermediate_stem='aSvas',pending_affix='kyac')),
    ('7.1.57','go',dict(affix='Am',corpus='Rgveda',verse_final=True),dict(alternatives=['gonAm','gavAm'])),
    ('7.2.26','vft',dict(affix='Ric+kta',sense='study'),dict(attested_branch='vftta',other_readings_unresolved=True)),
    ('7.2.32','hvf',dict(affix='kta+masculine_nominative_plural',prefix='pari',negated=True,corpus='Vedic'),dict(attested_form='aparihvftAH')),
    ('7.3.45','yA',dict(affix='ka',corpus='Vedic'),dict(intermediate_stem='yA',block_i_substitution=True)),
    ('7.4.38','deva',dict(affix='kyac',corpus='Kathaka_Yajus'),dict(intermediate_stem='devA',pending_affix='kyac'))]
    for rid,s,args,expected in rows:
        r=vedic_morphology(s,**args);self.assertEqual(r['value'],expected);self.assertEqual(r['trace'][0]['rule_id'],rid)
        neg=vedic_morphology(s,**dict(args,affix='other'));self.assertEqual(neg['status'],'unsupported');W.append(dict(report=r,negative=neg))
    for n,c,args in [(3,'vedic_school_members',dict(repeated=True)),(4,'adhvaryu_sacrifices',dict(never_neuter=True)),(5,'text_names',dict(adjacent_study=True)),(6,'nonliving_kinds',{}),(7,'region_names',dict(mixed_gender=True,village=False))]:
        r=collective_number(c,dvandva=True,**args);self.assertEqual(r['value'],['Eka']);self.assertEqual(r['trace'][0]['rule_id'],'2.4.'+str(n))
        neg=collective_number(c,dvandva=False,**args);self.assertEqual(neg['status'],'unsupported');W.append(dict(report=r,negative=neg))
    r=derive('homorganic',first='a',second='k',place_equal=True,effort_equal=True);self.assertFalse(r['value']);self.assertEqual(r['trace'][0]['rule_id'],'1.1.10');W.append(dict(report=r,kind='exclusion'))
    if os.getenv('CERT27_PADA_WITNESSES'):
        with open(os.environ['CERT27_PADA_WITNESSES'],'w') as f:json.dump(W,f,indent=2)
