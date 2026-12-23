# yeni versiyanı yukle/ qovluğuna qoyur: python3 burax.py 2.2.1 "nə dəyişdi" "başqa dəyişiklik"
# "Yenilə" düyməsi yukle/versiya.json faylını oxuyur, ona görə bu qovluq push olunan kimi yeniləmə hamıya çatır
import sys, os, json, hashlib
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', '..', 'yukle')
ver, notes = sys.argv[1], sys.argv[2:]
b = open(os.path.join(here, 'dist', 'OdlarYurdu.exe'), 'rb').read()
if b[:2] != b'MZ' or (ver + '-').encode() not in b: sys.exit('dist/OdlarYurdu.exe bu versiya deyil: əvvəl build.sh ' + ver)
os.makedirs(out, exist_ok=True); open(os.path.join(out, 'OdlarYurdu.exe'), 'wb').write(b)
json.dump({'surum': ver, 'fayl': 'OdlarYurdu.exe', 'sha256': hashlib.sha256(b).hexdigest(), 'olcu': len(b), 'qeyd': notes}, open(os.path.join(out, 'versiya.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('yukle/', ver, len(b))
