import importlib.util
import unittest
from pathlib import Path
from unittest import mock

import sh

SPEC = importlib.util.spec_from_file_location(
    'notifactory', Path(__file__).parent / 'skills/notifactory/jeeves.py',
)
notifactory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(notifactory)

URL = 'https://github.com/octo-org/octo-repo/pull/1'


def pull_request(status, head='old', checks=(), base='main'):
    return {
        'baseRefName': base,
        'headRefOid': head,
        'mergeStateStatus': status,
        'statusCheckRollup': [
            {'name': 'tests', 'conclusion': conclusion} for conclusion in checks
        ],
    }


class RebaseWhenBehindTests(unittest.TestCase):
    def run_against(self, *states, rebase_error=None):
        """Return the outcome and the number of rebases requested."""
        with (
            mock.patch.object(notifactory, '_default_branch', return_value='main'),
            mock.patch.object(notifactory, '_gh_json', side_effect=states),
            mock.patch.object(notifactory, '_gh', side_effect=rebase_error) as gh,
            mock.patch.object(notifactory.time, 'sleep'),
        ):
            outcome = notifactory._rebase_when_behind(URL)
        for call in gh.call_args_list:
            self.assertEqual(call.args, ('pr', 'update-branch', URL, '--rebase'))
        return outcome, gh.call_count

    def test_leaves_an_up_to_date_pull_request_alone(self):
        self.assertEqual(self.run_against(pull_request('CLEAN')), ((None, None), 0))

    def test_waits_until_github_computes_the_merge_state(self):
        self.assertEqual(
            self.run_against(pull_request('UNKNOWN'), pull_request('CLEAN')),
            ((None, None), 0),
        )

    def test_leaves_a_stacked_pull_request_alone(self):
        self.assertEqual(
            self.run_against(pull_request('BEHIND', base='feature')), ((None, None), 0),
        )

    def test_rebases_once_and_waits_for_the_checks(self):
        self.assertEqual(
            self.run_against(
                pull_request('BEHIND'),
                pull_request('BEHIND', checks=['CANCELLED']),
                pull_request('BLOCKED', head='new', checks=[None]),
                pull_request('CLEAN', head='new', checks=['SUCCESS']),
            ),
            ((None, 'new'), 1),
        )

    def test_rebases_again_when_the_base_moves(self):
        self.assertEqual(
            self.run_against(
                pull_request('BEHIND'),
                pull_request('BEHIND', head='new'),
                pull_request('CLEAN', head='newer'),
            ),
            ((None, 'newer'), 2),
        )

    def test_waits_for_checks_that_have_not_registered(self):
        self.assertEqual(
            self.run_against(
                pull_request('BEHIND', checks=['SUCCESS']),
                pull_request('CLEAN', head='new'),
                pull_request('CLEAN', head='new', checks=[None]),
                pull_request('CLEAN', head='new', checks=['SUCCESS']),
            ),
            ((None, 'new'), 1),
        )

    def test_recovers_from_an_outdated_behind_state(self):
        self.assertEqual(
            self.run_against(
                pull_request('BEHIND'),
                pull_request('BEHIND', head='new'),
                pull_request('CLEAN', head='new'),
            ),
            ((None, 'new'), 2),
        )

    def test_refuses_when_the_base_changes_after_the_rebase(self):
        (refusal, _), _ = self.run_against(
            pull_request('BEHIND'),
            pull_request('CLEAN', head='new', base='feature'),
        )
        self.assertIn('its base changed', refusal)

    def test_refuses_when_a_check_fails_after_the_rebase(self):
        (refusal, _), _ = self.run_against(
            pull_request('BEHIND'),
            pull_request('BLOCKED', head='new', checks=['FAILURE']),
        )
        self.assertIn('checks failed after the rebase: tests', refusal)

    def test_refuses_when_the_rebase_fails(self):
        error = sh.ErrorReturnCode_1('gh', b'', b'cannot rebase')
        (refusal, _), _ = self.run_against(
            pull_request('BEHIND'), rebase_error=error,
        )
        self.assertIn('rebase failed: cannot rebase', refusal)

    def test_gives_up_when_the_checks_never_settle(self):
        waiting = [pull_request('BLOCKED', head='new')] * (
            notifactory.REBASE_POLL_ATTEMPTS - 1
        )
        (refusal, _), _ = self.run_against(pull_request('BEHIND'), *waiting)
        self.assertIn('still BLOCKED', refusal)


class MergeAsyncTests(unittest.TestCase):
    def test_pins_the_merge_to_the_checked_commit(self):
        with mock.patch.object(
            notifactory, '_gh_json', return_value={'status': 'merged'},
        ) as gh_json:
            notifactory._merge_async(URL, notifactory.MergeMethod.squash, 'new')
        self.assertIn('sha=new', gh_json.call_args.args)


if __name__ == '__main__':
    unittest.main()
