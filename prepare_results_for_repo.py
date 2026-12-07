# ===============================================================
# DEPO İÇİN SONUÇ DOSYALARI — bu hücre makalenin parçası değildir, yalnızca bir kez çalıştırılır.
# Drive'daki final klasöründen GitHub deposuna konacak dosyaları BASE/github_results klasörüne kopyalar.
# Arama dosyalarından yalnızca makalede kullanılan algoritmaların kayıtları alınır;
# özgün dosyalara dokunulmaz. Ön koşul: Kurulum ve ayarlar hücresi (BASE, OUT).
# ===============================================================
import os, json, shutil

DST = f'{BASE}/github_results'; os.makedirs(DST, exist_ok=True)
KEEP = {   # dosya adı -> saklanacak 'algo' değerleri (None: bütün kayıtlar)
    'C_hybrid_full.jsonl': {'QIEA', 'GA', 'BGWO', 'ANOVA-K', 'mRMR-K', 'Ridge-K', 'PCA-K'},
    'N_hybrid_search_full_p20_i200_r30_b10.jsonl': {'GA-QIEA', 'BGWO-QIEA'},
    'Q_sfo_search.jsonl': {'GA-QIEA', 'BGWO-QIEA'},
    'P_hybrid_perrun_test.jsonl': {'GA-QIEA', 'BGWO-QIEA'},
    'T2_reduced_full_branch_5alg.jsonl': None,
    'CS_classifier_sensitivity.jsonl': None,
    'R_mlp_dvq.jsonl': None,
    'X_dualview_ablation.jsonl': None,
    'W_fusion_ablation.jsonl': None,
    'KF_classical_filter_control.jsonl': None,
    'KV_final_RD_DVQ_mlp.jsonl': None,
}
toplam = 0
for name, algos in KEEP.items():
    src_path = f'{OUT}/{name}'
    if not os.path.exists(src_path):
        print(f'[EKSİK] {name}: ilgili deney hücresi çalıştırılmamış'); continue
    kept = dropped = bad = 0
    with open(src_path, 'rb') as f, open(f'{DST}/{name}', 'w', encoding='utf-8') as g:
        for raw in f:
            line = raw.replace(b'\x00', b'').decode('utf-8', 'ignore').strip()
            if not line: continue
            for part in line.replace('}{', '}\n{').split('\n'):          # aynı satıra yapışmış kayıtları ayır
                try: rec = json.loads(part)
                except json.JSONDecodeError: bad += 1; continue
                if algos is None or rec.get('algo') in algos: g.write(json.dumps(rec, ensure_ascii=False) + '\n'); kept += 1
                else: dropped += 1
    mb = os.path.getsize(f'{DST}/{name}') / 1e6; toplam += mb
    print(f'{name:48s} {kept:6d} kayıt, {mb:6.1f} MB' + (f' | {dropped} kayıt dışarıda bırakıldı' if dropped else '') + (f' | {bad} bozuk satır atlandı' if bad else ''))
if os.path.exists(f'{OUT}/extract_times.json'): shutil.copy(f'{OUT}/extract_times.json', f'{DST}/extract_times.json')
print(f'\nToplam {toplam:.1f} MB -> {DST}')
print('Bu klasörün içeriğini deponun results/ klasörüne yükleyin. 100 MB üzerindeki dosyalar için Git LFS ya da Zenodo gerekir.')
