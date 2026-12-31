import argparse,json,unicodedata,unittest
from collections import Counter
from .common import run_cases,provenance

def normalize(s):
    s=unicodedata.normalize("NFKC",s).casefold()
    return "".join(" " if unicodedata.category(c).startswith("P") else c for c in s).split()

def edit_distance(reference,hypothesis):
    a,b=normalize(reference),normalize(hypothesis);prev=list(range(len(b)+1))
    for i,word in enumerate(a,1):
        curr=[i]
        for j,other in enumerate(b,1): curr.append(min(curr[-1]+1,prev[j]+1,prev[j-1]+(word!=other)))
        prev=curr
    return prev[-1],len(a)

class WERTests(unittest.TestCase):
    def test_normalization_and_errors(self):
        self.assertEqual(edit_distance("Hello, WORLD 3!","hello world 3"),(0,3))
        self.assertEqual(edit_distance("one two three","one four"),(2,3))
        self.assertEqual(edit_distance("one two",""),(2,2))

def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",required=True);p.add_argument("--config",default="config.yaml")
    a=p.parse_args();results={k:Counter() for k in ("clean","noisy")}
    for c,events,m,_ in run_cases(a.config,a.manifest):
        if c["category"] not in results: raise ValueError("G2 clean/noisy only")
        errors,n=edit_distance(c["reference"]," ".join(e.text for e in events))
        if n==0: raise ValueError("empty normalized reference")
        r=results[c["category"]];r["utterances"]+=1;r["errors"]+=errors;r["words"]+=n
        r["pipeline_errors"]+=sum(m["counts"].get(k,0) for k in ("stt_failures","delivery_failures","capture_queue_drops","utterance_queue_drops","raw_capture_drops","device_overruns"))
    report={}
    for k,r in results.items():
        wer=r["errors"]/r["words"] if r["words"] else None
        report[k]={**r,"wer":wer,"pass":r["utterances"]>=20 and wer is not None and wer<=(.10 if k=="clean" else .20) and not r["pipeline_errors"]}
    ok=all(r["pass"] for r in report.values())
    print(json.dumps({"gate":"G2","pass":ok,"results":report,"provenance":provenance(a.config)},indent=2))
    return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
