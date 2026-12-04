"""Membangun dasbor HTML statis dari tabel hasil (tanpa data tingkat baris).

Membaca tables/ dan reports/audit/, menulis dashboard/index.html yang berdiri sendiri
(tanpa koneksi internet). Jalankan dari akar proyek:  python src/build_dashboard.py
"""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import json

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / 'tables'
OUT = ROOT / 'dashboard'


def bulat(x, d=2):
    """Pembulatan setengah ke atas (7,305 -> 7,31), sama dengan artikel."""
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def id_num(x, d=2):
    s = f'{bulat(x, d):,.{d}f}'
    s = s.replace(',', '#').replace('.', ',').replace('#', '.')
    return s.replace('-', '\u2212')


def main():
    audit = json.loads((ROOT / 'reports/audit/summary.json').read_text(encoding='utf-8'))
    m = pd.read_csv(T / 'model_metrik.csv')
    uji = m[m.tahap.str.startswith('uji')]
    skor = uji.groupby('model').skor_utama_mae_2stasiun.first()
    gab = uji[uji.kelompok == 'Gabungan'].set_index('model')
    boot = pd.read_csv(T / 'model_bootstrap_uji.csv').set_index('model')
    bulan = pd.read_csv(T / 'eda_pola_bulanan.csv')
    tingkat = pd.read_csv(T / 'error_per_tingkat_uji.csv')
    stat = pd.read_csv(T / 'eda_statistik_deskriptif.csv').set_index('station')
    cov = pd.read_csv(ROOT / 'reports/audit/coverage_by_station_year.csv')
    cfg = json.loads((T / 'model_konfigurasi.json').read_text(encoding='utf-8'))

    nama_model = {'mean_train': 'Rata-rata latih', 'persistence': 'Persistensi',
                  'linear': 'Regresi linear (terpilih)', 'rf': 'Random Forest'}
    data = {
        'bulanan': {st: g.sort_values('bulan').rata_rata.round(2).tolist() for st, g in bulan.groupby('station')},
        'bulanan_n': {st: g.sort_values('bulan').n_hari.astype(int).tolist() for st, g in bulan.groupby('station')},
        'skor': [{'model': nama_model[k], 'nilai': bulat(skor[k], 2), 'raw': round(float(skor[k]), 4)} for k in ['mean_train', 'persistence', 'linear', 'rf']],
        'tingkat': [{'tingkat': r.tingkat_teramati_ug_m3, 'n': int(r.n), 'persistensi': r.MAE_persistence,
                     'linear': r.MAE_linear} for r in tingkat.itertuples()],
    }
    kpi = [
        (id_num(audit['raw_rows'], 0), 'rekaman PM2.5 per jam', f"dari {id_num(audit['expected_hourly_slots'], 0)} slot kalender"),
        (id_num(audit['coverage_pct'], 2) + '%', 'cakupan jam', f"celah terpanjang {id_num(audit['longest_missing_hours'], 0)} jam"),
        (id_num(audit['days_ge18_hours'], 0), 'stasiun–hari dengan target', 'aturan ≥ 18 dari 24 jam'),
        (id_num(skor['linear']), 'MAE uji 2023 (µg/m³)', f"regresi linear · persistensi {id_num(skor['persistence'])}"),
        (id_num(gab.loc['linear', 'R2']), 'R² gabungan uji 2023', f"n = {int(gab.loc['linear', 'n'])} stasiun–hari"),
        (id_num(boot.loc['linear', 'selisih_vs_persistensi_rata2']), 'selisih MAE vs persistensi',
         f"IK95% {id_num(boot.loc['linear', 'selisih_CI95_bawah'])} s.d. {id_num(boot.loc['linear', 'selisih_CI95_atas'])}"),
    ]
    kpi_html = '\n'.join(f'<div class="tile"><div class="big">{a}</div><div class="lbl">{b}</div><div class="sub">{c}</div></div>'
                         for a, b, c in kpi)
    stat_rows = '\n'.join(
        f"<tr><td>{st}</td><td>{id_num(r.n_hari_target, 0)}</td><td>{id_num(r.cakupan_hari_pct, 1)}%</td><td>{id_num(r.rata_rata)}</td>"
        f"<td>{id_num(r['median'])}</td><td>{id_num(r.persentil_95)}</td><td>{id_num(r.maksimum)}</td></tr>" for st, r in stat.iterrows())
    cov_rows = '\n'.join(
        f"<tr><td>{r.station_name.split(' - ')[0]}</td><td>{r.year_wib}</td><td>{id_num(r.received_hours, 0)} / {id_num(r.expected_hours, 0)}</td>"
        f"<td>{id_num(r.coverage_pct, 2)}%</td><td>{r.days_ge18_hours} / {r.expected_days}</td></tr>" for r in cov.itertuples())
    v = cfg['versi_perangkat_lunak']

    html = TEMPLATE.replace('__KPI__', kpi_html).replace('__STAT__', stat_rows).replace('__COV__', cov_rows) \
        .replace('__DATA__', json.dumps(data, ensure_ascii=False)) \
        .replace('__VERSI__', f"Python {v['python']}, pandas {v['pandas']}, numpy {v['numpy']}, scikit-learn {v['scikit-learn']}")
    OUT.mkdir(exist_ok=True)
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    print('Ditulis:', (OUT / 'index.html').relative_to(ROOT))


TEMPLATE = r'''<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dasbor PM2.5 Jakarta 2020–2023 · Kelompok 7</title>
<style>
.viz-root{--surface-1:#ffffff;--surface-2:#f4f5f7;--text-primary:#191919;--text-secondary:#666666;--grid:#e3e5e8;
--series-1:#257de0;--series-2:#f47230;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--text-primary);background:var(--surface-1)}
@media (prefers-color-scheme:dark){.viz-root{--surface-1:#191919;--surface-2:#242424;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333;--series-1:#338ced;--series-2:#e76624}}
body{margin:0}.viz-root{min-height:100vh}
main{max-width:1100px;margin:0 auto;padding:28px 24px 48px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:17px;margin:0 0 2px}p.meta{color:var(--text-secondary);margin:0 0 20px;font-size:14px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:24px}
.tile{background:var(--surface-2);border-radius:10px;padding:14px 16px}.big{font-size:28px;font-weight:650;font-variant-numeric:tabular-nums}
.lbl{font-size:13px}.sub{font-size:12px;color:var(--text-secondary)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:20px}
.card{background:var(--surface-2);border-radius:10px;padding:16px 18px}.card .cap{color:var(--text-secondary);font-size:13px;margin:0 0 8px}
svg{display:block;width:100%;height:auto;overflow:visible}svg text{fill:var(--text-secondary);font-size:11px}
.legend{display:flex;gap:16px;font-size:13px;margin:4px 0 6px}.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:4px 8px;border-bottom:1px solid var(--grid)}
th:first-child,td:first-child{text-align:left}th{color:var(--text-secondary);font-weight:600}
details{margin-top:8px;font-size:13px}summary{cursor:pointer;color:var(--text-secondary)}
#tip{position:fixed;pointer-events:none;background:var(--text-primary);color:var(--surface-1);padding:6px 9px;border-radius:6px;font-size:12px;opacity:0;transition:opacity .1s;white-space:nowrap}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;font-size:14px;margin:0}dt{font-weight:600}dd{margin:0;color:var(--text-secondary)}
.note{font-size:13px;color:var(--text-secondary);margin-top:24px}
</style></head>
<body><div class="viz-root"><main>
<h1>Dasbor PM2.5 Jakarta 2020–2023</h1>
<p class="meta">Kelompok 7 · Pengantar Big Data · Universitas Singaperbangsa Karawang · Sumber: AirNow via EPA RSIG, snapshot 6 September 2026 · Periode 1 Jan 2020–31 Des 2023 (WIB) · Dua stasiun Kedutaan AS (Jakarta Pusat, Jakarta Selatan)</p>
<div class="tiles">__KPI__</div>
<div class="grid">
<section class="card"><h2>Rata-rata PM2.5 harian per bulan</h2><p class="cap">µg/m³, 2020–2023 digabung; puncak Juni–Agustus</p>
<div class="legend"><span><i class="sw" style="background:var(--series-1)"></i>Jakarta Selatan</span><span><i class="sw" style="background:var(--series-2)"></i>Jakarta Pusat</span></div>
<svg id="c1" viewBox="0 0 520 260" role="img" aria-label="Grafik garis rata-rata bulanan dua stasiun"></svg>
<details><summary>Tampilkan sebagai tabel</summary><table id="t1"></table></details></section>
<section class="card"><h2>Skor utama uji 2023 per model</h2><p class="cap">Rata-rata MAE dua stasiun (µg/m³); lebih kecil lebih baik. Model dipilih di validasi 2022.</p>
<svg id="c2" viewBox="0 0 520 260" role="img" aria-label="Grafik batang skor utama"></svg></section>
<section class="card"><h2>Galat menurut tingkat konsentrasi teramati</h2><p class="cap">MAE uji 2023 (µg/m³). Model unggul di 20–50 µg/m³, kalah dari persistensi di atas 50.</p>
<div class="legend"><span><i class="sw" style="background:var(--series-2)"></i>Persistensi</span><span><i class="sw" style="background:var(--series-1)"></i>Regresi linear</span></div>
<svg id="c3" viewBox="0 0 520 260" role="img" aria-label="Grafik batang galat per tingkat"></svg>
<details><summary>Tampilkan sebagai tabel</summary><table id="t3"></table></details></section>
<section class="card"><h2>Statistik harian dan kelengkapan</h2><p class="cap">Target harian (µg/m³) dan cakupan jam per stasiun–tahun</p>
<table><tr><th>Stasiun</th><th>Hari</th><th>Cakupan</th><th>Rata-rata</th><th>Median</th><th>P95</th><th>Maks.</th></tr>__STAT__</table>
<details open><summary>Cakupan per tahun</summary><table><tr><th>Stasiun</th><th>Tahun</th><th>Jam diterima</th><th>Cakupan</th><th>Hari ≥ 18 jam</th></tr>__COV__</table></details></section>
</div>
<section class="card" style="margin-top:20px"><h2>Definisi</h2><dl style="margin-top:8px">
<dt>PM2.5</dt><dd>Konsentrasi partikel ≤ 2,5 µm dalam µg/m³ (parameter airnow.pm25), bukan indeks.</dd>
<dt>Target harian</dt><dd>Rata-rata jam valid (QC 0, ≥ 0) pada hari kalender WIB bila ≥ 18 dari 24 jam tersedia; selain itu kosong, tanpa imputasi.</dd>
<dt>Persistensi</dt><dd>Prediksi hari ini = konsentrasi kemarin.</dd>
<dt>Skor utama</dt><dd>Rata-rata MAE Jakarta Pusat dan Jakarta Selatan dengan bobot sama.</dd>
<dt>Pembagian</dt><dd>Latih 2020–2021, validasi 2022, uji 2023 (latih ulang 2020–2022).</dd>
<dt>IK95%</dt><dd>Interval bootstrap blok 7 hari, 2.000 ulangan.</dd></dl></section>
<p class="note">Evaluasi akademik berbasis arsip, bukan sistem peringatan dini atau penilaian kepatuhan baku mutu. Dua stasiun tidak mewakili seluruh Jakarta. Data AirNow bersifat awal. Dibangun otomatis oleh <code>src/build_dashboard.py</code> dari <code>tables/</code> (__VERSI__).</p>
</main><div id="tip" role="tooltip"></div></div>
<script>
const D=__DATA__;const css=n=>getComputedStyle(document.querySelector('.viz-root')).getPropertyValue(n).trim();
const fmt=(x,d=2)=>x.toFixed(d).replace('.',',');const tip=document.getElementById('tip');
const show=(e,h)=>{tip.innerHTML=h;tip.style.opacity=1;tip.style.left=(e.clientX+12)+'px';tip.style.top=(e.clientY-10)+'px'};const hide=()=>tip.style.opacity=0;
const NS='http://www.w3.org/2000/svg';function el(p,t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e}
function axisY(s,x0,x1,y,v,lab){el(s,'line',{x1:x0,x2:x1,y1:y,y2:y,stroke:css('--grid'),'stroke-width':1});const t=el(s,'text',{x:x0-6,y:y+4,'text-anchor':'end'});t.textContent=lab}
const BL=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
// Chart 1: lines
(function(){const s=document.getElementById('c1');const L=44,R=500,T=14,B=228;const ys=v=>B-(v/60)*(B-T);const xs=i=>L+i*(R-L)/11;
for(let v=0;v<=60;v+=20)axisY(s,L,R,ys(v),v,v);BL.forEach((b,i)=>{const t=el(s,'text',{x:xs(i),y:B+16,'text-anchor':'middle'});t.textContent=b});
const S=[['Jakarta Selatan','--series-1'],['Jakarta Pusat','--series-2']];
S.forEach(([st,c])=>{const v=D.bulanan[st];el(s,'path',{d:v.map((y,i)=>(i?'L':'M')+xs(i)+' '+ys(y)).join(' '),fill:'none',stroke:css(c),'stroke-width':2,'stroke-linejoin':'round'});
const t=el(s,'text',{x:R+4,y:ys(v[11])+4});t.textContent=st.replace('Jakarta ','');t.style.fill=css('--text-primary')});
const cross=el(s,'line',{y1:T,y2:B,stroke:css('--text-secondary'),'stroke-width':1,opacity:0});
const dots=S.map(([st,c])=>el(s,'circle',{r:4,fill:css(c),stroke:css('--surface-2'),'stroke-width':2,opacity:0}));
el(s,'rect',{x:L,y:T,width:R-L,height:B-T,fill:'transparent'}).addEventListener('mousemove',e=>{const r=s.getBoundingClientRect();const px=(e.clientX-r.left)*520/r.width;
const i=Math.max(0,Math.min(11,Math.round((px-L)/((R-L)/11))));cross.setAttribute('x1',xs(i));cross.setAttribute('x2',xs(i));cross.setAttribute('opacity',1);
S.forEach(([st],k)=>{dots[k].setAttribute('cx',xs(i));dots[k].setAttribute('cy',ys(D.bulanan[st][i]));dots[k].setAttribute('opacity',1)});
show(e,`<b>${BL[i]}</b><br>Selatan ${fmt(D.bulanan['Jakarta Selatan'][i])} (n=${D.bulanan_n['Jakarta Selatan'][i]})<br>Pusat ${fmt(D.bulanan['Jakarta Pusat'][i])} (n=${D.bulanan_n['Jakarta Pusat'][i]})`)});
s.lastChild.addEventListener('mouseleave',()=>{hide();cross.setAttribute('opacity',0);dots.forEach(d=>d.setAttribute('opacity',0))});
document.getElementById('t1').innerHTML='<tr><th>Bulan</th><th>Selatan</th><th>Pusat</th></tr>'+BL.map((b,i)=>`<tr><td>${b}</td><td>${fmt(D.bulanan['Jakarta Selatan'][i])}</td><td>${fmt(D.bulanan['Jakarta Pusat'][i])}</td></tr>`).join('')})();
// Chart 2: horizontal bars
(function(){const s=document.getElementById('c2');const L=170,R=470,T=10,rowH=56;const xs=v=>L+(v/14)*(R-L);
for(let v=0;v<=14;v+=2){el(s,'line',{x1:xs(v),x2:xs(v),y1:T,y2:T+4*rowH,stroke:css('--grid')});const t=el(s,'text',{x:xs(v),y:T+4*rowH+14,'text-anchor':'middle'});t.textContent=v}
D.skor.forEach((d,i)=>{const y=T+i*rowH+14,h=26;const t=el(s,'text',{x:L-8,y:y+h/2+4,'text-anchor':'end'});t.textContent=d.model;t.style.fill=css('--text-primary');
const sel=d.model.includes('terpilih');const b=el(s,'rect',{x:L,y,width:xs(d.nilai)-L,height:h,rx:4,fill:css('--series-1'),opacity:sel?1:.45});
const v=el(s,'text',{x:xs(d.nilai)+6,y:y+h/2+4});v.textContent=fmt(d.nilai);v.style.fill=css('--text-primary');
const hit=el(s,'rect',{x:0,y:y-8,width:520,height:h+16,fill:'transparent'});hit.addEventListener('mousemove',e=>show(e,`<b>${d.model}</b><br>Skor utama ${fmt(d.raw,3)} µg/m³`));hit.addEventListener('mouseleave',hide)})})();
// Chart 3: grouped bars
(function(){const s=document.getElementById('c3');const L=44,R=510,T=14,B=220;const ys=v=>B-(v/14)*(B-T);const gw=(R-L)/4,bw=34;
for(let v=0;v<=14;v+=2)axisY(s,L,R,ys(v),v,v);
D.tingkat.forEach((d,i)=>{const cx=L+gw*i+gw/2;[['persistensi','--series-2',-1],['linear','--series-1',1]].forEach(([k,c,o])=>{const x=cx+(o<0?-bw-1:1);
el(s,'rect',{x,y:ys(d[k]),width:bw,height:B-ys(d[k]),rx:3,fill:css(c)});const t=el(s,'text',{x:x+bw/2,y:ys(d[k])-5,'text-anchor':'middle'});t.textContent=fmt(d[k],1);t.style.fill=css('--text-primary');
const hit=el(s,'rect',{x:x-2,y:T,width:bw+4,height:B-T,fill:'transparent'});hit.addEventListener('mousemove',e=>show(e,`<b>${d.tingkat} µg/m³</b> (n=${d.n})<br>${k=='linear'?'Regresi linear':'Persistensi'}: MAE ${fmt(d[k])}`));hit.addEventListener('mouseleave',hide)});
const t=el(s,'text',{x:cx,y:B+16,'text-anchor':'middle'});t.textContent=d.tingkat+' (n='+d.n+')'});
document.getElementById('t3').innerHTML='<tr><th>Tingkat</th><th>n</th><th>Persistensi</th><th>Regresi linear</th></tr>'+D.tingkat.map(d=>`<tr><td>${d.tingkat}</td><td>${d.n}</td><td>${fmt(d.persistensi)}</td><td>${fmt(d.linear)}</td></tr>`).join('')})();
</script></body></html>'''

if __name__ == '__main__':
    main()
