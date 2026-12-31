import argparse,signal,sys,threading,time
from dataclasses import replace
from .config import load_config,validate
from .metrics import Log
from .pipeline import EarPipeline

def main(argv=None,default_sink=None):
    p=argparse.ArgumentParser(description="AgentEar M1 (untrusted sensory input)")
    p.add_argument("--config",default="config.yaml")
    p.add_argument("--file",help="Override source with permitted file")
    p.add_argument("--sink",choices=["stdout","websocket"],default=default_sink)
    p.add_argument("--room-consent",action="store_true")
    p.add_argument("--audio-permission",action="store_true")
    p.add_argument("--duration",type=float,help="End after this many seconds (mic only)")
    a=p.parse_args(argv);log=Log()
    try:
        cfg=load_config(a.config)
        if a.file: cfg=replace(cfg,capture=replace(cfg.capture,kind="file",path=a.file))
        if a.sink: cfg=replace(cfg,sink=replace(cfg.sink,kind=a.sink))
        validate(cfg);live=cfg.capture.kind=="mic"
        if a.duration is not None and (not live or a.duration<=0): p.error("--duration must be positive and mic only")
        if live and (not a.room_consent or not sys.stdin.isatty()): p.error("live microphone requires --room-consent and interactive terminal")
        if not live and not a.audio_permission: p.error("file/stream requires --audio-permission")
        log("initializing",source=cfg.capture.kind,sink=cfg.sink.kind,device="cpu")
        pipe=EarPipeline(cfg,room_consent=a.room_consent,log=log)
    except Exception as exc: log("startup_error",reason=type(exc).__name__);return 1
    stop=threading.Event()
    def request_stop(*_):
        stop.set()
        if live: pipe.mute()
        else: pipe.source.halt.set()
    for sig in (signal.SIGINT,signal.SIGTERM): signal.signal(sig,request_stop)
    if live:
        print("LISTENING — room consent confirmed. Press ENTER or Ctrl+C to MUTE / END.",file=sys.stderr,flush=True)
        def keyboard_mute():
            try: sys.stdin.readline()
            finally: request_stop()
        threading.Thread(target=keyboard_mute,daemon=True).start()
    if stop.is_set(): return 0
    pipe.start();begin=time.monotonic()
    try:
        while not pipe.done.wait(.05):
            if stop.is_set() or pipe.fatal or (a.duration is not None and time.monotonic()-begin>=a.duration): break
    finally:
        if live:
            pipe.mute();print("MUTED — releasing microphone.",file=sys.stderr,flush=True)
        ok=pipe.stop(discard=live)
    return 0 if ok else 1

if __name__=="__main__": raise SystemExit(main())
