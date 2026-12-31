import argparse,json
from collections import Counter
from .common import run_cases,provenance

def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",required=True);p.add_argument("--config",default="config.yaml");a=p.parse_args()
    counts=Counter();failures=[]
    for c,events,m,_ in run_cases(a.config,a.manifest):
        cat=c["category"];counts[cat]+=1;seq=[e.seq for e in events];m=m["counts"]
        if cat=="non_speech":
            counts["non_speech_vad_segments"]+=m.get("closed_utterances",0)
            counts["non_speech_blank_transcripts"]+=m.get("blank_transcripts",0)
            counts["non_speech_emitted_events"]+=len(events)
        if bool(events)!=(cat!="non_speech") or seq!=list(range(1,len(events)+1)) or any(m.get(k,0) for k in ("delivery_failures","stt_failures","capture_queue_drops","utterance_queue_drops","raw_capture_drops","device_overruns")): failures.append(c["id"])
    ok=all(counts[k]>0 for k in ("clean","noisy","non_speech")) and not failures
    print(json.dumps({"gate":"G1-real-fixtures","pass":ok,"counts":dict(counts),"failed_ids":failures,"provenance":provenance(a.config)},indent=2))
    return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
