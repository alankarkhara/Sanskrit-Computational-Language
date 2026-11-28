"""Non-destructive versioned envelope validation and migration policy."""
from copy import deepcopy
from .schemas import validate
class MigrationError(ValueError): pass

def migrate(record, target='scl.gate/1'):
    if not isinstance(record,dict) or not validate(record,record.get('schema')):
        raise MigrationError('unknown or malformed source record')
    if record['schema'] == target:
        return deepcopy(record)
    # No certified cross-schema field mapping has been established.
    raise MigrationError('no validated migration for these schema versions')
