import unittest,json
from unittest.mock import patch
from ear.config import Config,SinkConfig,validate
from ear.events import HearEvent
from ear.sinks import WebsocketSink

class SinkTests(unittest.TestCase):
    def test_remote_requires_tls_optin_and_env_token(self):
        for uri in ("ws://example.org:8765","ws://user:pass@127.0.0.1:8765","ws://127.0.0.1:8765?token=x"):
            with self.assertRaises(ValueError): validate(Config(sink=SinkConfig(kind="websocket",uri=uri,allow_remote=True)))
        with patch.dict("os.environ",{},clear=True):
            with self.assertRaises(ValueError): WebsocketSink(SinkConfig(kind="websocket",uri="wss://example.org",allow_remote=True))
    def test_mock_connection_failure_and_backoff(self):
        called=[]
        async def fail(*a,**k): called.append(1);raise OSError("test")
        s=WebsocketSink(SinkConfig(kind="websocket"),connector=fail)
        e=HearEvent(1.,500,"hello","en",None,1,"file")
        self.assertFalse(s.emit(e));self.assertFalse(s.emit(e));self.assertEqual(len(called),1);s.close()
    def test_real_loopback_transport(self):
        try: from websockets.sync.server import serve
        except ImportError: self.skipTest("websockets unavailable")
        from queue import Queue
        from threading import Thread
        q=Queue()
        def handler(ws): q.put(ws.recv(timeout=3))
        with serve(handler,"127.0.0.1",0) as server:
            worker=Thread(target=server.serve_forever,daemon=True);worker.start()
            try:
                port=server.socket.getsockname()[1]
                sink=WebsocketSink(SinkConfig(kind="websocket",uri=f"ws://127.0.0.1:{port}"))
                try:
                    self.assertTrue(sink.emit(HearEvent(1.,500,"loopback","en",None,1,"file")))
                    self.assertEqual(json.loads(q.get(timeout=3))["text"],"loopback")
                finally: sink.close()
            finally: server.shutdown();worker.join(3)
