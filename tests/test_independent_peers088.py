import unittest,subprocess,sys,socket,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PeerIntegration(unittest.TestCase):
    def test_two_separate_os_processes(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        server=subprocess.Popen([sys.executable,'agent088_peer.py','server','--port',str(port)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            self.assertEqual(server.stdout.readline().strip(),'READY')
            client=subprocess.run([sys.executable,'agent088_peer.py','client','--port',str(port),'--source','core080/examples/grounded_agents_088.scl'],cwd=ROOT,capture_output=True,text=True,timeout=10)
            self.assertEqual(client.returncode,0,client.stderr)
            self.assertTrue(json.loads(client.stdout)['verified'])
            self.assertEqual(json.loads(client.stdout)['result']['value'],42)
            self.assertEqual(server.wait(timeout=10),0)
            self.assertNotEqual(server.pid,0)
        finally:
            if server.poll() is None:server.kill();server.wait()
            if server.stdout is not None:server.stdout.close()
            if server.stderr is not None:server.stderr.close()
if __name__=='__main__':unittest.main()
