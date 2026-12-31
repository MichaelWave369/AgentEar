from abc import ABC,abstractmethod
import asyncio,os,sys,time
from urllib.parse import urlsplit
from .config import is_loopback

class Sink(ABC):
    @abstractmethod
    def emit(self,e): ...
    def close(self): pass

class StdoutSink(Sink):
    def __init__(self,stream=None): self.stream=stream or sys.stdout
    def emit(self,e):
        print(e.to_json(),file=self.stream,flush=True);return True

class WebsocketSink(Sink):
    """Outbound connection only; drop after uncertain send."""
    def __init__(self,config,log=None,connector=None):
        self.config=config;self.log=log or (lambda *a,**k:None)
        u=urlsplit(config.uri)
        if u.scheme not in ("ws","wss") or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("invalid websocket URI")
        self.token=os.environ.get(config.token_env)
        if not is_loopback(u.hostname) and (not config.allow_remote or u.scheme!="wss" or not self.token):
            raise ValueError("remote websocket requires opt-in, WSS and bearer token")
        if self.token and ("\r" in self.token or "\n" in self.token): raise ValueError("invalid token")
        self.connector=connector;self.conn=self.loop=None;self.next_attempt=0.;self.backoff=config.backoff_initial
    async def _connect(self):
        if self.connector is None:
            from websockets.asyncio.client import connect
            # Fail closed on redirection; review compatibility on selected dependency.
            class NoRedirect(connect):
                def process_redirect(self,exc): return exc
            connector=NoRedirect
        else: connector=self.connector
        headers={"Authorization":"Bearer "+self.token} if self.token else None
        self.conn=await connector(self.config.uri,additional_headers=headers,proxy=None,open_timeout=self.config.connect_timeout,
                close_timeout=self.config.close_timeout,max_queue=1,max_size=65536,compression=None)
    async def _send(self,e):
        if self.conn is None: await asyncio.wait_for(self._connect(),self.config.connect_timeout)
        await asyncio.wait_for(self.conn.send(e.to_json()),self.config.connect_timeout)
    async def _close(self):
        conn,self.conn=self.conn,None
        if conn is not None:
            try: await asyncio.wait_for(conn.close(),self.config.close_timeout)
            except Exception:
                transport=getattr(conn,"transport",None)
                if transport: transport.abort()
    def emit(self,e):
        if time.monotonic()<self.next_attempt:
            self.log("websocket_drop",seq=e.seq,reason="backoff");return False
        if self.loop is None: self.loop=asyncio.new_event_loop()
        try:
            self.loop.run_until_complete(self._send(e));self.backoff=self.config.backoff_initial;return True
        except Exception as exc:
            self.log("websocket_drop",seq=e.seq,reason=type(exc).__name__)
            self.loop.run_until_complete(self._close())
            self.next_attempt=time.monotonic()+self.backoff;self.backoff=min(self.config.backoff_max,self.backoff*2)
            return False
    def close(self):
        if self.loop is not None:
            self.loop.run_until_complete(self._close());self.loop.close();self.loop=None
