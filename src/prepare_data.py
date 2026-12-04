"""Verify the snapshot and construct a complete WIB time grid and daily targets."""
from pathlib import Path
import pandas as pd
import numpy as np
import json, hashlib, shutil, csv, math
from datetime import datetime, timezone
root=Path(__file__).resolve().parents[1]
base=root/'data/raw'
out=root/'data'
for p in [out,out/'processed',root/'reports/audit']:p.mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'metadata/download_manifest.json').read_text(encoding='utf-8'))
assert {m['year_wib'] for m in manifest}=={'2020','2021','2022','2023'},'Incomplete downloads'
frames=[]
for m in manifest:
 p=base/m['filename']
 if not p.exists():raise FileNotFoundError(f'{p} belum ada. Jalankan python src/download_data.py atau salin empat TSV ke data/raw/ (lihat README).')
 if hashlib.sha256(p.read_bytes()).hexdigest()!=m['sha256']:raise ValueError(f'Checksum {p.name} tidak cocok dengan manifest; jangan lanjutkan sebelum diperiksa.')
 d=pd.read_csv(p,sep='\t');d.columns=d.columns.str.strip();assert len(d)==m['rows']
 d['source_file']=p.name;frames.append(d)
d=pd.concat(frames,ignore_index=True)
d=d.rename(columns={'Timestamp(UTC)':'timestamp_utc','LONGITUDE(deg)':'longitude','LATITUDE(deg)':'latitude','STATION(-)':'rsig_station_id','pm25(ug/m3)':'pm25_ug_m3','SITE_NAME':'source_site_metadata'})
d['source_site_metadata']=d['source_site_metadata'].str.strip()
d['site_code']=d['source_site_metadata'].str.split(';').str[0]
d['parameter_code']=d['source_site_metadata'].str.split(';').str[1]
d['qc_code']=pd.to_numeric(d['source_site_metadata'].str.extract(r'qc:(\d+)')[0])
d['timestamp_utc']=pd.to_datetime(d['timestamp_utc'],utc=True)
d['timestamp_wib']=d['timestamp_utc'].dt.tz_convert('Asia/Jakarta')
assert (d['timestamp_utc'].dt.minute==0).all() and (d['timestamp_utc'].dt.second==0).all()
assert d['parameter_code'].eq('88101').all()
keys=['site_code','timestamp_utc']
dups=d.duplicated(keys,keep=False)
if dups.any():
 d.loc[dups].to_csv(root/'reports/audit/duplicate_records.csv',index=False)
 raise ValueError('Duplicate site/time records require review')
assert set(d.site_code)=={'360JK1010001','360JK1010002'}
assert (d.timestamp_wib>=pd.Timestamp('2020-01-01',tz='Asia/Jakarta')).all()
assert (d.timestamp_wib<pd.Timestamp('2024-01-01',tz='Asia/Jakarta')).all()
stationmap={'360JK1010001':'Jakarta Selatan - US Embassy','360JK1010002':'Jakarta Pusat - US Embassy'}
d['station_name']=d['site_code'].map(stationmap)
coordlist=d[['site_code','rsig_station_id','longitude','latitude']].drop_duplicates()
coordlist.to_csv(root/'metadata/station_coordinates.csv',index=False)
# Name mapping inferred by matching downloaded coordinates to DLH 2023 Table 1.
assert (d.loc[d.site_code.eq('360JK1010001'),'longitude']-106.793287).abs().max()<.001
assert (d.loc[d.site_code.eq('360JK1010002'),'longitude']-106.834489).abs().max()<.001
assert (d.loc[d.site_code.eq('360JK1010001'),'latitude']+6.236677).abs().max()<.001
assert (d.loc[d.site_code.eq('360JK1010002'),'latitude']+6.182458).abs().max()<.001
d['usable_for_daily']=(d.qc_code.eq(0)&np.isfinite(d.pm25_ug_m3)&d.pm25_ug_m3.ge(0))
d['record_present']=True
timeindex=pd.date_range('2020-01-01','2024-01-01',inclusive='left',freq='h',tz='Asia/Jakarta')
idx=pd.MultiIndex.from_product([list(stationmap),timeindex],names=['site_code','timestamp_wib'])
grid=d.set_index(['site_code','timestamp_wib']).reindex(idx).reset_index()
grid['station_name']=grid.site_code.map(stationmap)
grid['timestamp_utc']=grid.timestamp_wib.dt.tz_convert('UTC')
grid['record_present']=grid.record_present.astype('boolean').fillna(False).astype(bool)
grid['usable_for_daily']=grid.usable_for_daily.astype('boolean').fillna(False).astype(bool)
grid['year_wib']=grid.timestamp_wib.dt.year
grid['date_wib']=grid.timestamp_wib.dt.strftime('%Y-%m-%d')
grid['month_wib']=grid.timestamp_wib.dt.strftime('%Y-%m')
grid['pm25_for_daily']=grid.pm25_ug_m3.where(grid.usable_for_daily)
daily=grid.groupby(['site_code','station_name','date_wib'],as_index=False).agg(hours_received=('record_present','sum'),hours_usable=('usable_for_daily','sum'),mean_available_hours_ug_m3=('pm25_for_daily','mean'))
daily['coverage_fraction']=daily.hours_usable/24
daily['meets_18_hour_rule']=daily.hours_usable.ge(18)
daily['pm25_daily_ug_m3']=daily.mean_available_hours_ug_m3.where(daily.meets_18_hour_rule)
daily['year_wib']=daily.date_wib.str[:4].astype(int)
# 18/24 is an explicit project coverage rule, not a regulatory certification.
rows=[]
for (code,year),g in grid.groupby(['site_code','year_wib']):
 a=daily[(daily.site_code==code)&(daily.year_wib==year)]
 rows.append({'site_code':code,'station_name':stationmap[code],'year_wib':int(year),'expected_hours':len(g),'received_hours':int(g.record_present.sum()),'usable_hours':int(g.usable_for_daily.sum()),'missing_hours':int((~g.record_present).sum()),'coverage_pct':float(g.usable_for_daily.mean()*100),'expected_days':len(a),'days_ge18_hours':int(a.meets_18_hour_rule.sum()),'days_below18_hours':int((~a.meets_18_hour_rule).sum()),'days_no_data':int(a.hours_received.eq(0).sum()),'minimum_hourly_ug_m3':float(g.pm25_ug_m3.min()),'maximum_hourly_ug_m3':float(g.pm25_ug_m3.max())})
audit=pd.DataFrame(rows)
monthly=grid.groupby(['site_code','station_name','month_wib'],as_index=False).agg(expected_hours=('timestamp_wib','size'),received_hours=('record_present','sum'),usable_hours=('usable_for_daily','sum'))
monthly['missing_hours']=monthly.expected_hours-monthly.received_hours
monthly['coverage_pct']=100*monthly.usable_hours/monthly.expected_hours
missing=[]
for code,g in grid.groupby('site_code'):
 mask=~g.record_present; groups=(mask!=mask.shift()).cumsum()
 for _,h in g[mask].groupby(groups[mask]):missing.append({'site_code':code,'station_name':stationmap[code],'first_missing_hour_wib':h.timestamp_wib.iloc[0].isoformat(),'last_missing_hour_wib':h.timestamp_wib.iloc[-1].isoformat(),'missing_hours':len(h)})
# Preserve missing values and original precision in the data exports.
cols=['site_code','station_name','timestamp_utc','timestamp_wib','pm25_ug_m3','qc_code','record_present','usable_for_daily','longitude','latitude','rsig_station_id','source_file','source_site_metadata']
grid[cols].to_csv(out/'processed/pm25_hourly_wib_2020_2023.csv',index=False)
daily.to_csv(out/'processed/pm25_daily_wib_2020_2023.csv',index=False)
audit.to_csv(root/'reports/audit/coverage_by_station_year.csv',index=False)
monthly.to_csv(root/'reports/audit/coverage_by_station_month.csv',index=False)
pd.DataFrame(missing).sort_values('missing_hours',ascending=False).to_csv(root/'reports/audit/missing_intervals.csv',index=False)
summary={'raw_rows':len(d),'expected_hourly_slots':len(grid),'missing_hourly_slots':int((~grid.record_present).sum()),'usable_rows':int(d.usable_for_daily.sum()),'coverage_pct':float(grid.usable_for_daily.mean()*100),'duplicate_site_hours':int(dups.sum()),'negative_values':int(d.pm25_ug_m3.lt(0).sum()),'zero_values':int(d.pm25_ug_m3.eq(0).sum()),'null_pm25_in_received_rows':int(d.pm25_ug_m3.isna().sum()),'quality_codes':{str(k):int(v) for k,v in d.qc_code.value_counts().items()},'expected_station_days':len(daily),'days_ge18_hours':int(daily.meets_18_hour_rule.sum()),'days_below18_hours':int((~daily.meets_18_hour_rule).sum()),'earliest_wib':d.timestamp_wib.min().isoformat(),'latest_wib':d.timestamp_wib.max().isoformat(),'longest_missing_hours':max(x['missing_hours'] for x in missing),'audit_utc':datetime.now(timezone.utc).isoformat()}
# Preserve the source snapshot manifest unchanged.
(root/'reports/audit/summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
# Source provenance is already included in metadata/.
# Independent spot-check of an aggregated station-day using stdlib CSV and math.fsum.
first=daily[daily.hours_usable.eq(24)].iloc[0]
vals=d[(d.site_code==first.site_code)&(d.timestamp_wib.dt.strftime('%Y-%m-%d')==first.date_wib)&d.usable_for_daily].pm25_ug_m3.tolist()
assert len(vals)==24 and math.isclose(math.fsum(vals)/24,first.pm25_daily_ug_m3,abs_tol=1e-10)
assert len(grid)==1461*24*2 and len(daily)==1461*2
assert audit.received_hours.sum()==len(d)
assert sum(x['missing_hours'] for x in missing)==summary['missing_hourly_slots']
assert daily.loc[~daily.meets_18_hour_rule,'pm25_daily_ug_m3'].isna().all()
for p in [out/'processed/pm25_hourly_wib_2020_2023.csv',out/'processed/pm25_daily_wib_2020_2023.csv']:
 with p.open(encoding='utf-8',newline='') as f:n=sum(1 for _ in csv.reader(f))-1
 assert n==(len(grid) if 'hourly' in p.name else len(daily))
print(json.dumps(summary,indent=2));print(audit.to_string(index=False))
