import argparse,json,math,sys,unittest
from .common import run_cases,provenance
from ear.config import load_config

def p95_upper(bins,bin_ms):
    n=sum(bins);threshold=math.ceil(.95*n);acc=0
    for i,k in enumerate(bins):
        acc+=k
        if n and acc>=threshold: return {"n":n,"p95_upper_ms":i*bin_ms if i<len(bins)-1 else None,"overflow":bins[-1]}
    return {"n":0,"p95_upper_ms":None,"overflow":0}

class HistogramTests(unittest.TestCase):
    def test_conservative_upper_bound(self):
        self.assertEqual(p95_upper([0,19,1,0],10)["p95_upper_ms"],10)
        self.assertIsNone(p95_upper([0,0,1],10)["p95_upper_ms"])

def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",required=True);p.add_argument("--config",default="config.yaml")
    p.add_argument("--configured-sink",action="store_true",help="Actually emit permitted audio transcripts to configured sink")
    a=p.parse_args();cfg=load_config(a.config);combined={};bad=events_count=case_count=0
    for c,events,m,hist in run_cases(a.config,a.manifest,a.configured_sink):
        if c["category"]=="non_speech": continue
        case_count+=1;events_count+=len(events)
        bad+=int(not events)+sum(m["counts"].get(k,0) for k in ("delivery_failures","stt_failures","missing_latency","invalid_latency","capture_queue_drops","utterance_queue_drops","raw_capture_drops","device_overruns"))
        for key,bins in hist.items(): combined[key]=[a+b for a,b in zip(combined.get(key,[0]*len(bins)),bins)]
    result={k:p95_upper(v,cfg.operations.latency_bin_ms) for k,v in combined.items()}
    ok=a.configured_sink and case_count>=20 and not bad and len(result)==2 and all(v["n"]==events_count and v["p95_upper_ms"] is not None and v["p95_upper_ms"]<2000 and not v["overflow"] for v in result.values())
    print(json.dumps({"gate":"G3","pass":ok,"sink":cfg.sink.kind if a.configured_sink else "collector-only; diagnostic","cases":case_count,"errors":bad,"latency":result,"provenance":provenance(a.config)},indent=2),file=sys.stderr)
    return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
