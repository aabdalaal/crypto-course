"""يبني بيانات المشهدين لمقرّر Crypto-Course ويتحقّق من كلّ رقم.
المصدر: الكتاب، الباب 12، مثال 12.1 (p=23, g=5, a=6, b=15) وإطار «جرّب بنفسك» للمعمل 53 (مفتاحا مالوري 9 و10)."""
import json,re,sys,html
p,g,a,b=23,5,6,15
A,B,K=pow(g,a,p),pow(g,b,p),pow(g,a*b,p)
assert (A,B,K)==(8,19,2)
# سرّ مالوري: أصغر m يعطي المفتاحين المذكورين في الكتاب (9 مع أليس، 10 مع بوب)
m=min(x for x in range(1,p-1) if pow(pow(g,x,p),a,p)==9 and pow(pow(g,x,p),b,p)==10)
M=pow(g,m,p); KA,KB=pow(M,a,p),pow(M,b,p)
assert (m,M,KA,KB)==(9,11,9,10) and pow(A,m,p)==KA and pow(B,m,p)==KB

def load(f):
    s=open(f,encoding='utf-8').read(); k=s.index('=')
    return s[:k].strip(), json.loads(s[k+1:].strip().rstrip(';'))
def walk(o,fn,key=''):
    if isinstance(o,str): return fn(o,key)
    if isinstance(o,dict): return {k:walk(v,fn,k) for k,v in o.items()}
    if isinstance(o,list): return [walk(v,fn,key) for v in o]
    return o
def strs(o):
    out=[]; walk(o,lambda s,k: out.append((k,s)) or s); return out

used={}
def R(pairs):
    def f(s,k):
        for x,y in pairs:
            if x in s: used[x]=used.get(x,0)+1; s=s.replace(x,y)
        return s
    return f

NUM=[ # أرقام مالوري (تُطبَّق على اللغتين)
 ('m = 3','m = 9'),('M = 10','M = 11'),('5^3 mod 23 = 10','5^9 mod 23 = 11'),('5³ mod 23 = 10','5⁹ mod 23 = 11'),
 ('10^6 mod 23 = 6','11^6 mod 23 = 9'),('8^3 mod 23 = 6','8^9 mod 23 = 9'),('19^3 mod 23 = 5','19^9 mod 23 = 10'),
 ('10^{15} mod 23 = 5','11^{15} mod 23 = 10'),('K₁ = 6','K₁ = 9'),('K₂ = 5','K₂ = 10'),
 ('لأنّ 10 ليست','لأنّ 11 ليست'),('10 is not a power','11 is not a power'),
 ('فالرقم 10 نفسه هو 5³ mod 23','فالرقم 11 نفسه هو 5⁹ mod 23'),('so 10 is itself 5³ mod 23','so 11 is itself 5⁹ mod 23'),
 ('فتحصل على 6','فتحصل على 9'),('فيحصل على 5','فيحصل على 10'),('بالمفتاح 6','بالمفتاح 9'),('بالمفتاح 5','بالمفتاح 10'),
 ('gets 6','gets 9'),('gets 5;','gets 10;'),('with key 6','with key 9'),('with key 5','with key 10'),
 ('لا يصلح للرقم 10','لا يصلح للرقم 11'),('does not fit 10','does not fit 11'),('توقيع بوب على 10','توقيع بوب على 11'),('by Bob on 10','by Bob on 11'),
 ('مفتاحاً قيمته 6','مفتاحاً قيمته 9'),('مفتاحاً قيمته 5','مفتاحاً قيمته 10'),('a key of 6','a key of 9'),('a key of 5','a key of 10'),
 ('6 مع أليس و5 مع بوب','9 مع أليس و10 مع بوب'),('6 with Alice, 5 with Bob','9 with Alice, 10 with Bob'),
]
AR=[ # مصطلحات المسرد والكتاب، وإحالات الأبواب (للنصوص العربية فقط)
 ('هجوم الوسيط','هجوم الرجل في الوسط'),('اللوغاريتم المنفصل','اللوغاريتم المتقطّع'),('السريّة','السرّية'),
 ('البنية التحتية للمفتاح العام','البنية التحتية للمفاتيح العامة'),('الشهادة الرقميّة','الشهادة الرقمية'),('الشهادة الرقمية','الشهادة الرقمية'),
 ('الذي يطرحه أحد تمارين الوحدة','الذي يعرضه الكتاب في الباب الثاني عشر (شكل 12.1)'),
 ('في هذه الوحدة','في الباب التاسع'),('في الوحدة التاسعة','في الباب الثاني عشر'),
 ('من المثال المحلول في الكتاب ومن تمرين الحساب في الوحدة الخامسة','من مثال 12.1 المحلول في الباب الثاني عشر من الكتاب'),
 ('من مثال الكتاب المحلول','من مثال 12.1 المحلول في الباب الثاني عشر'),
 ('Diffie–Hellman','ديفي–هيلمان'),
]
EN=[
 ('set in one of this unit\'s exercises','shown in Chapter 12 of the book (Figure 12.1)'),('in this unit','in Chapter 9'),('in Unit 9','in Chapter 12'),
 ('from the book\'s worked example and the Unit 5 calculation exercise','from worked example 12.1 in Chapter 12 of the book'),
 ('from the book\'s worked example','from worked example 12.1 in Chapter 12'),
]
NOTE_M_AR='أمّا سرّ مالوري m = 9 فمختارٌ ليطابق المفتاحين اللذين يذكرهما الكتاب للمعمل 53 (9 مع أليس، و10 مع بوب)'
NOTE_M_EN="Mallory's secret m = 9 is chosen to match the two keys the book gives for lab 53 (9 with Alice, 10 with Bob)"

def fix(d):
    d=walk(d,lambda s,k: R(NUM)(s,k))
    d=walk(d,lambda s,k: R(EN)(s,k) if k.endswith('_en') else R(AR)(s,k))
    def note(s,k):
        s=re.sub(r'أمّا سرّ مالوري m = 9 (في الخطوة الأخيرة )?فمن اختيار المشهد للتوضيح',NOTE_M_AR,s)
        s=re.sub(r"Mallory's secret m = 9 (in the last step )?is the scene's own choice for illustration",NOTE_M_EN,s)
        return s
    return walk(d,note)

SRC={'dh':'src/dh.js','mitm':'src/mitm.js'}
out={}
for key,f in SRC.items():
    name,d=load(f); d=fix(d); out[key]=(name,d)

dh=out['dh'][1]; mi=out['mitm'][1]
dh['title']='تبادل مفاتيح ديفي–هيلمان'
mi['title']='هجوم الرجل في الوسط على ديفي–هيلمان'
mi['title_en']='Man-in-the-middle on Diffie–Hellman'
# المصطلح عند أوّل ظهور: العربي ثمّ الإنجليزي
dh['lead']=dh['lead'].replace('سرٌّ مشترك من قيمٍ علنية','تبادل مفاتيح ديفي–هيلمان (Diffie–Hellman Key Exchange): سرٌّ مشترك من قيمٍ علنية',1)
mi['lead']='هجوم الرجل في الوسط (Man-in-the-Middle): تبادلٌ صحيح، ثمّ مالوري في الطريق، ثمّ مفتاحان بدل مفتاح، ثمّ التوقيع الذي يكشفها.'
# بروتوكول STS كما في الكتاب
mi['notes'][0]['items'].insert(1,{
 't':'يبسّط المشهد العلاج بتوقيع بوب وحده. أمّا الكتاب فيعرض بروتوكول المحطة-إلى-المحطة (STS): يوقّع كلّ طرفٍ على الإسهامين معاً، فيُصادَق الطرفان كلاهما، ويُبطل ذلك الرجلَ في الوسط من الجهتين.',
 't_en':'The scene simplifies the cure to Bob signing alone. The book presents the Station-to-Station protocol (STS): each side signs both contributions together, so both parties are authenticated and the man in the middle is defeated in both directions.'})
mi['notes'][2]['items']=[
 {'t':'من المسرد: هجوم الرجل في الوسط، وتبادل مفاتيح ديفي–هيلمان، وديفي–هيلمان المُصادَق، وبروتوكول المحطة-إلى-المحطة (STS)، والشهادة الرقمية، وسلطة التصديق (CA)، والمصادقة، والمفتاح العام، والمفتاح الخاص، والسرّية، والسلامة، والتوافر، والبنية التحتية للمفاتيح العامة (PKI).',
  't_en':'In the glossary: هجوم الرجل في الوسط (man-in-the-middle), تبادل مفاتيح ديفي–هيلمان (Diffie–Hellman key exchange), ديفي–هيلمان المُصادَق (authenticated Diffie–Hellman), STS, الشهادة الرقمية (digital certificate), سلطة التصديق (CA), المصادقة (authentication), المفتاح العام/الخاص (public/private key), السرّية/السلامة/التوافر (confidentiality, integrity, availability) and PKI.'},
 {'t':'ليست في المسرد بعد: التوقيع الرقمي (Digital Signature) بمعناه العامّ، وحجب الخدمة (Denial of Service).',
  't_en':'Not yet in the glossary: التوقيع الرقمي (digital signature) in its general sense, and حجب الخدمة (denial of service).'}]
dh['notes'][3]['items']=[
 {'t':'من المسرد: تبادل مفاتيح ديفي–هيلمان، والسرّ المشترك، ومشكلة اللوغاريتم المتقطّع (DLP)، والمولّد / الجذر البدائي، والمفتاح العابر، والتشفير المتناظر، والنصّ المشفّر، وهجوم الرجل في الوسط، والمفتاح العام، والمفتاح الخاص، والشهادة الرقمية، وسلطة التصديق، والبنية التحتية للمفاتيح العامة (PKI).',
  't_en':'In the glossary: تبادل مفاتيح ديفي–هيلمان (Diffie–Hellman key exchange), السرّ المشترك (shared secret), مشكلة اللوغاريتم المتقطّع (DLP), المولّد (generator), المفتاح العابر (ephemeral key), التشفير المتناظر (symmetric cryptography), النصّ المشفّر (ciphertext), هجوم الرجل في الوسط (man-in-the-middle), public/private key, الشهادة الرقمية (digital certificate), سلطة التصديق (CA) and PKI.'},
 {'t':'ليست في المسرد بعد: مفتاح الجلسة (Session Key)، والتنصّت السلبي (Passive Eavesdropping)، والتوقيع الرقمي (Digital Signature) بمعناه العامّ، والعدد الأوّليّ (Prime). ويقابل «عمليّة الباقي» في المسرد «الحسابيات النمطية» (Modular Arithmetic). ويُسمّى g في الكتاب «الأساس» و«المولّد».',
  't_en':'Not yet in the glossary: session key, passive eavesdropping, digital signature in its general sense, and prime. The glossary\'s term for modulo arithmetic is الحسابيات النمطية (modular arithmetic). The book calls g both «الأساس» (base) and «المولّد» (generator).'}]

# ---- التحقّق ----
bad=[]
def chk(key,d):
    for k,s in strs(d):
        t=s.replace('^{','^').replace('}','')
        sup=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789')
        for x,e,r in re.findall(r'(\d+)\s*(?:\^|(?=[⁰-⁹]))\s*([0-9⁰¹²³⁴⁵⁶⁷⁸⁹]+)\s*mod\s*23\s*=\s*(\d+)',t):
            if pow(int(x),int(e.translate(sup)),23)!=int(r): bad.append((key,k,x,e,r))
        for f in ['هجوم الوسيط','المنفصل','السريّة','للمفتاح العام (','الوحدة الخامسة','الوحدة التاسعة','Unit 5','Unit 9','m = 3','M = 10','K₁ = 6','K₂ = 5']:
            if f in s: bad.append((key,k,'forbidden',f))
        if not k.endswith('_en') and 'Diffie' in s and 'Diffie–Hellman Key Exchange' not in s: bad.append((key,k,'latin DH in Arabic'))
for key,(n,d) in out.items(): chk(key,d)
# أرقام الشارات والحزم
P=mi['pills']
assert P['m']['t']=='m = 9' and P['Mv']['t']=='M = 11' and P['K1']['t']=='K₁ = 9' and P['K2']['t']=='K₂ = 10'
for d in (dh,mi):
    d['pills']['KA6']['t']=f'K = {KA}'; d['pills']['KB5']['t']=f'K = {KB}'
mi['steps'][2]['know']['rows'][2]['c'][0]['v']=f'+K = {KA}'; mi['steps'][2]['know']['rows'][2]['c'][2]['v']=f'+K = {KB}'
dh['steps'][6]['know']['rows'][3]['c']=[f'+K = {KA}',f'+K₁ = {KA}\nK₂ = {KB}',f'+K = {KB}']
for k,s in strs(mi)+strs(dh):
    if re.fullmatch(r'\+?K = [56]',s): bad.append(('residual key',k,s))
missing=[x for x,_ in NUM+AR+EN if x not in used and x not in ('الشهادة الرقمية',)]
print('unused rules:',missing)
if bad: print(*bad,sep='\n'); sys.exit(1)
import os
for key,(n,d) in out.items():
    open(f'scene_data_{"dh" if key=="dh" else "dh_mitm"}.js','w',encoding='utf-8').write(n+' = '+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
print('OK: m=%d M=%d K_A=%d K_B=%d; all mod-23 claims verified'%(m,M,KA,KB))
