"""One deterministic, journalled retry; no LLM, search or quota reset."""
import copy
import json
import os
from . import paths, context_packets


def prepare(cfg, st, capture):
    if st.get('context_pack_repairs', 0) != 0:
        return None
    normal = cfg.get('night', {}).get('input_chars_per_file', 8000)
    if type(normal) is not int or normal <= 8000:
        return None
    root = paths.WORKSPACE.resolve()
    try:
        root.relative_to(paths.PROJECT_ROOT.resolve())
        journal = root / 'packing-repair-001.json'
        if journal.exists() or journal.is_symlink():
            raise ValueError('repair already recorded')
        root.mkdir(parents=True, exist_ok=True)
        record = {'schema_version': 1, 'handler': 'optional_context_8000',
                  'trigger': 'packet_too_large', 'repair_limit': 1,
                  'files_before': capture.records,
                  'unchanged': ['card', 'required_inputs', 'evidence_bundle',
                                'context_cap', 'quotas', 'acceptance'],
                  'author_attempts_before': st.get('request_answer_attempts', 0),
                  'limitation': 'Optional prefixes omitted explicitly; not semantic summaries.'}
        with journal.open('x', encoding='utf-8') as f:
            json.dump(record, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
    except (OSError, ValueError):
        raise context_packets.ContextError('repair_journal_failed') from None
    st['context_pack_repairs'] = 1
    st['context_pack_repair_journal'] = journal.relative_to(paths.PROJECT_ROOT.resolve()).as_posix()
    fixed = copy.deepcopy(cfg)
    fixed['night']['recovery_optional_chars'] = 8000
    return fixed
