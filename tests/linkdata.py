"""Cross-check the exported USB observations without accessing any devices.

Original timestamps are reduced to millisecond precision in the public
files. An interval formed by subtracting two rounded values can therefore
differ by a millisecond. The counts are exact.
"""
import csv
import json
from datetime import datetime
from pathlib import Path
from statistics import median

folder = Path(__file__).resolve().parents[1] / 'hardware' / 'usb'

def summary(name):
    d = json.loads((folder / (name+'.json')).read_text())
    assert d['phase'] == name and d['date'] == '2026-12-16'
    assert d['timezone'] == 'America/Chicago'
    return d

def rows(name):
    with (folder / (name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

def duration(start,stop):
    return (datetime.fromisoformat(stop)-datetime.fromisoformat(start)).total_seconds()

def same(x,y,precision=0.0011):
    assert abs(x-y) <= precision, (x,y)

def distribution(samples,reported,tolerance=0.0001):
    values=sorted(samples)
    calculated=dict(min=values[0],max=values[-1],median=median(values),
                    p95=values[(95*len(values)-1)//100])
    for key,actual in calculated.items():
        same(actual,reported[key],tolerance)

def stable(port):
    assert not port['events'] and port['sameIdentity']
    assert port['recorded']>=119 and port['portSampleIndexSpan']>3500
    assert port['gapAbove3s']==0
    assert port['portStatus']==[4357] and port['connectCount']==[20]
    assert port['devicePower']==[2] and port['portPower']==[3]
    for key in ['over','enumerationFailures','currentEOF2']:
        assert port[key]==[0]

def legacy(part):
    d=summary(part)
    stable(d['port'])
    m=d['observation']
    r=rows(part)
    assert len(r)==m['reads']==m['success']==m['unchanged']==241
    assert m['stableDevice']
    assert [int(x['index']) for x in r]==list(range(len(r)))
    assert m['bulkTransfers']==sum(int(x['packets']) for x in r)==18*len(r)
    for key in ['status','usb_error','overcurrent','enumfail','now_eof2']:
        assert {x[key] for x in r}=={'0'}
    for key in ['same_id','unchanged','pre','post']:
        assert {x[key] for x in r}=={'1'}
    assert all(x['connects']=='20' and x['device_power']=='2' and x['port_power']=='3' for x in r)
    distribution([float(x['ms']) for x in r],m['ms'])
    distribution([float(x['longest_ms']) for x in r],m['longest_bulk_transfer_ms'])
    stamps=[float(x['t']) for x in r]
    distribution([y-x for x,y in zip(stamps,stamps[1:])],m['spacing'],0.0011)
    same(m['elapsed'],stamps[-1]-stamps[0]+float(r[-1]['ms'])/1000)
    same(m['elapsed'],duration(m['first'],m['last']))
    return len(r)

def native():
    d=summary('D')
    stable(d['port'])
    m=d['observation']
    r=rows('D')
    batches=rows('D-batches')
    assert len(batches)==m['completedBatches']==49
    assert len(r)==m['valid']==m['attempts']==m['nova']==245
    assert [int(x['validIndex']) for x in r]==list(range(1,len(r)+1))
    assert all(x['batch']==str(i//5+1) for i,x in enumerate(r))
    assert all(int(x['index'])==i+1 and int(x['valid'])==5 for i,x in enumerate(batches))
    for key in ('attempts','valid','timeout','nova','done','other','packets'):
        assert sum(int(b[key]) for b in batches)==m[key]
    assert m['packets']==18*len(r)
    assert m['timeout']==m['done']==m['other']==0
    assert m['lastBatch']==batches[-1]['end']
    same(duration(m['launched'],m['lastBatch']),m['throughLastBatch'])
    same(duration(m['launched'],m['lastRecord']),m['elapsed'])
    distribution([float(x['ms']) for x in r],m['ms'])
    return len(r)

def operation_keys():
    data=rows('keys8')
    captured=json.loads((folder.parent/'v8/manifest.json').read_text())['frames']
    keyed=[r for r in captured if r['key'] is not None]
    assert len(keyed)==len(data)==82
    assert keyed[0]['key']=='zoom'
    for row,screen in zip(data,keyed):
        assert int(row['index'])==screen['index']
        assert int(row['sameBytes'])==(folder.parent/'v8'/(screen['name']+'.bin')).stat().st_size==768
        assert float(row['transportMS'])<=float(row['delayMS'])
    assert all(a['time']<=b['time'] for a,b in zip(data,data[1:]))
    assert float(data[0]['finalTimeoutMS'])>3500 and not data[0]['deferredMS']
    assert all(x['deferredMS'] and not x['finalTimeoutMS'] for x in data[1:])
    for key,want in [('transportMS',15.7),('delayMS',21.0),('lcdMS',310.4)]:
        same(round(median(float(x[key]) for x in data),1),want)
    return len(keyed)


def standby():
    d=summary('E')
    assert d['mode']=='standby' and d['transport']=='NovaView 3.2 native IOKit'
    stable(d['port'])
    o=d['observation']
    assert not o['events'] and o['matchedKernelLogEntries']==0
    same(duration(o['launched'],o['through']),o['elapsed'])
    a,b=o['reads']
    assert duration(a['local'],b['local'])-b['ms']/1000>=3600
    for read in a,b:
        assert read['view']=='nova' and read['pre']==read['post']==1
        assert read['packets']==18 and read['ms']>0 and read['connects']==20
        assert read['portPower']==3 and read['devicePower']==2
        assert read['overcurrent']==read['enum']==read['eof2Now']==0
    batch,=o['batches']
    assert batch['attempts']==batch['valid']==2 and batch['timeout']==0
    assert batch['packets']==36 and batch['times']==[a['ms'],b['ms']]
    print('Standby E: two successful reads separated by at least one hour, same registry identity.')

def check():
    a=summary('B')['A']
    same(duration(a['first'],a['until']),a['duration'])
    stable(a['mac'])
    assert a['until']==summary('B')['observation']['first']
    assert legacy('B')+legacy('C')+native()==727
    assert operation_keys()==82
    standby()
    print('USB observations: passive A, 727/727 reads in B-D and 82 remote key records matched, without connecting.')

if __name__=='__main__':
    check()
