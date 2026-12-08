import json, glob, os
import sys; HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+'/'
keys=json.load(open(HERE+'/keys2.json'))
SR_RX=[r"^za (\d+) d$", r"^isteklo pre (\d+) d$", r"^ističe danas$", r"^Troškovi (\d{4})\. ›$", r"^ukupno (.+)$", r"^(\d+) točenja$",
 r"^([A-Z]{3}) / km, (.+) km$", r"^([A-Z]{3}) / km$", r"^još (.+) km \(na (.+) km\)$", r"^prekoračeno (.+) km$", r"^najkasnije (.+)$",
 r"^montirane (.+?) na (.+) km$", r"^montirane (.+)$", r"^pređeno od tada (.+) km$", r"^Poslednja kupovina: (.+)$", r"^Izveštaj od (.+)$",
 r"^Period: (\d{4})\.$", r"^do (\d+) vozila$", r"^Besplatna verzija čuva do (\d+) vozila\. Pro verzija \(uskoro\) donosi neograničen broj vozila za porodicu ili firmu\.$"]
ORDER=['en','de','fr','it','es','pt','ca','nl','sv','da','nb','fi','is','ga','mt','et','lv','lt','pl','cs','sk','sl','hr','bs','hu','ro','bg','mk','sq','el','tr','ru','uk']
langs=[["sr","Srpski","sr-Latn-RS"]]; DICT={}; rx={}; w={}
files={os.path.basename(f)[:-4] for f in glob.glob(D+'*.txt') if not f.endswith('_template_en.txt')}
assert files==set(ORDER), (files^set(ORDER))
for L in ORDER:
    lines=open(D+L+'.txt',encoding='utf-8').read().rstrip('\n').split('\n')
    NK=len(keys); assert len(lines)==1+NK+19+21, (L,len(lines))
    code,name,loc=lines[0].split('|'); assert code==L
    langs.append([code,name,loc])
    tr=lines[1:1+NK]; assert len(tr)==len(keys)
    d={'🚗 Car Service Book':'🚗 Car Service Book'}; d.update(dict(zip(keys,tr)))
    DICT[L]=d
    rx[L]=[[p,r] for p,r in zip(SR_RX,lines[1+NK:1+NK+19])]+[[r"^(\d{4})\.$","$1"]]
    w[L]=lines[1+NK+19:1+NK+40]; assert len(w[L])==21
FN = r'''
window.I18N_FN = (() => {
  const W = (L, i) => (window.I18N_DATA.w[L] || [])[i];
  const WHEN = { 'za mesec dana': 0, 'za 7 dana': 1, sutra: 2, danas: 3 };
  const KIND = { servis: 2, podsetnik: 3, 'točenje goriva': 4, gume: 5, 'trošak': 6 };
  return [
    [/^(Novo|Izmeni): (.+)$/, (m, a, b, L) => W(L, a === 'Novo' ? 0 : 1) + ': ' + (KIND[b] != null ? W(L, KIND[b]) : b)],
    [/^(Servis|Gume): (.+)$/, (m, a, b, L, t) => t(a) + ': ' + t(b)],
    [/^(⏰ )?(.+) ističe (za mesec dana|za 7 dana|sutra|danas)$/, (m, p, a, wh, L, t) => (p || '') + t(a) + ' ' + W(L, 7 + WHEN[wh])],
    [/^(.+): (.+) ističe (za mesec dana|za 7 dana|sutra|danas) \((.+)\)\.$/, (m, n, a, wh, d, L, t) => n + ': ' + t(a) + ' ' + W(L, 7 + WHEN[wh]) + ' (' + d + ').'],
    [/^🔧 Servis (za mesec dana|za 7 dana|sutra|danas)$/, (m, wh, L) => W(L, 11 + WHEN[wh])],
    [/^(.+): servis je zakazan (za mesec dana|za 7 dana|sutra|danas) \((.+)\)\.$/, (m, n, wh, d, L) => n + ': ' + W(L, 15 + WHEN[wh]) + ' (' + d + ').'],
    [/^(Štampa nije uspela|Kopija nije sačuvana): (.*)$/, (m, a, b, L) => W(L, a === 'Štampa nije uspela' ? 19 : 20) + ': ' + b],
  ];
})();
'''
out='/* Prevodi za Car Service Book (srpski je osnovni jezik). Napravljeno iz scripts/lang/*.txt */\n'
out+='window.I18N_LANGS = '+json.dumps(langs,ensure_ascii=False)+';\n'
out+='window.I18N_DATA = '+json.dumps({"dict":DICT,'rx':rx,'w':w},ensure_ascii=False,indent=0)+';\n'+FN
open(HERE+'/../www/i18n.js','w',encoding='utf-8').write(out)
print(len(langs), len(out))
