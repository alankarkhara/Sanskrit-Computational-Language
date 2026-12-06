"""v0.9.8 restart-durable, serialized nonce consumption for PURE operations.

SQLite BEGIN IMMEDIATE serializes competing processes. A successful execution
commits the nonce together with a digest of its signed evidence. Caller must
provide a trusted persistent database path and manage its permissions/backups.
This is not crash-atomic external tool execution and is NOT a distributed ledger.
"""
import sqlite3
from .verified096 import execute, ExecutionDenied
from .grounded088 import digest

class DurableReplayStore:
    def __init__(self,path):
        self.path=str(path)
        self.db=sqlite3.connect(self.path,timeout=15,isolation_level=None)
        self.db.execute('PRAGMA busy_timeout=15000')
        self.db.execute('CREATE TABLE IF NOT EXISTS used_nonce (authority TEXT NOT NULL, nonce TEXT NOT NULL, evidence_digest TEXT NOT NULL, PRIMARY KEY (authority,nonce))')
    def close(self): self.db.close()
    def __enter__(self): return self
    def __exit__(self,*_): self.close()
    def execute_once(self,contract,objects,grant,approved,authority_pub,owner_pub,executor_private,now):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            nonce=grant['grant']['nonce']
            if self.db.execute('SELECT 1 FROM used_nonce WHERE authority=? AND nonce=?',(authority_pub,nonce)).fetchone():
                raise ExecutionDenied('replayed grant (durable)')
            # Fresh in-memory set permits existing verifier to perform all checks.
            # SQLite uniqueness and writer lock protect against other processes.
            evidence=execute(contract,objects,grant,approved,authority_pub,owner_pub,executor_private,now,set())
            self.db.execute('INSERT INTO used_nonce VALUES (?,?,?)',(authority_pub,nonce,digest(evidence)))
            self.db.execute('COMMIT')
            return evidence
        except BaseException:
            self.db.execute('ROLLBACK')
            raise
