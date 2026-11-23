import json
import unittest
from autonomy.document_repair import canonical_claims


class DocumentRepairTests(unittest.TestCase):
    def test_exact_envelope_is_lossless(self):
        claims = [{'id': 'C01', 'quote': 'Exact words', 'status': 'supported'}]
        raw = json.dumps({'schema_version': 1, 'request_id': 'same', 'claims': claims})
        self.assertEqual(json.loads(canonical_claims(raw, 'same')), claims)

    def test_list_unchanged(self):
        self.assertEqual(canonical_claims(' [ ] ', 'same'), ' [ ] ')

    def test_duplicate_keys_cannot_drop_claims(self):
        for raw in ('{"schema_version":1,"request_id":"same","claims":[1],"claims":[]}',
                    '[{"id":"C1","id":"C2"}]'):
            with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
                canonical_claims(raw, 'same')

    def test_wrong_request_and_unknown_fields_fail_closed(self):
        for value in ({'schema_version': 1, 'request_id': 'other', 'claims': []},
                      {'schema_version': 1, 'request_id': 'same', 'claims': [], 'extra': 'lost'},
                      {'schema_version': True, 'request_id': 'same', 'claims': []},
                      {'schema_version': 1, 'request_id': 'same', 'claims': {}}, {}):
            with self.assertRaises(ValueError): canonical_claims(json.dumps(value), 'same')

    def test_supported_reference_does_not_erase_explicit_topic_gap(self):
        from autonomy import request_research
        card = {'spec': {'research_policy': {'topics': ['topic'], 'min_sources': 2, 'min_domains': 1}}}
        claims = [{'id': 'C1', 'status': 'supported', 'source_url': 'https://a.org/one'},
                  {'id': 'C2', 'status': 'supported', 'source_url': 'https://a.org/two'}]
        decision = {'completion_status': 'partial', 'limitations': ['coverage incomplete'],
                    'coverage': [{'topic': 'topic', 'claim_ids': ['C1'], 'gap': 'Evidence weak'}]}
        result = request_research.check_coverage(card, claims, decision)
        self.assertFalse(result['coverage_complete'])
        self.assertEqual(len(result['gaps']), 1)
        decision['completion_status'] = 'complete'
        with self.assertRaises(ValueError): request_research.check_coverage(card, claims, decision)


if __name__ == '__main__':
    unittest.main()
