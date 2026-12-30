import json
import os
import shutil
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests
from authlib.integrations.requests_client import OAuth2Session

from PyViCare.PyViCareAbstractOAuthManager import TOKEN_URL
from PyViCare.PyViCareBrowserOAuthManager import ViCareBrowserOAuthManager


class ViCareBrowserOAuthManagerTest(unittest.TestCase):

    def setUp(self):
        self.stored_token = {
            'access_token': 'expired-access-token',
            'token_type': 'Bearer',
            'expires_in': 0,
            'refresh_token': 'stored-refresh-token',
        }

    def _create_manager_with_stored_token(self):
        oauth_session = OAuth2Session('client_id', token=self.stored_token)
        with tempfile.TemporaryDirectory() as temp_dir:
            token_file = os.path.join(temp_dir, 'token.json')
            with open(token_file, mode='w') as json_file:
                json.dump(self.stored_token, json_file)

            with patch('PyViCare.PyViCareBrowserOAuthManager.OAuth2Session', return_value=oauth_session):
                return ViCareBrowserOAuthManager('client_id', token_file)

    def _renew_token_and_capture_request(self):
        manager = self._create_manager_with_stored_token()

        captured_requests = []

        def fake_request(method, url, **kwargs):
            captured_requests.append({'method': method, 'url': url, **kwargs})

            response = Mock()
            response.status_code = 200
            response.json.return_value = {
                'access_token': 'new-access-token',
                'token_type': 'Bearer',
                'refresh_token': 'new-refresh-token',
            }
            return response

        with patch.object(requests.Session, 'request', side_effect=fake_request):
            manager.renewToken()

        return manager, captured_requests

    def test_renew_token_sends_stored_refresh_token_to_token_endpoint(self):
        _, captured_requests = self._renew_token_and_capture_request()

        self.assertEqual(1, len(captured_requests))
        request = captured_requests[0]
        self.assertEqual('POST', request['method'])
        self.assertEqual(TOKEN_URL, request['url'])
        self.assertEqual(
            {'grant_type': 'refresh_token', 'refresh_token': 'stored-refresh-token'},
            request['data'])

    def test_renew_token_updates_session_token(self):
        manager, _ = self._renew_token_and_capture_request()
        self.assertEqual('new-access-token', manager.oauth_session.token['access_token'])


class ViCareBrowserOAuthManagerTokenFileTest(unittest.TestCase):

    def setUp(self):
        temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp_dir)
        self.token_file = os.path.join(temp_dir, 'token.json')
        with open(self.token_file, mode='w') as json_file:
            json.dump({
                'access_token': 'expired-access-token',
                'token_type': 'Bearer',
                'expires_in': 3600,
                'expires_at': 1,
                'refresh_token': 'refresh-token-0',
            }, json_file)

        # Like a server that rotates refresh tokens: each one works only once.
        self.valid_refresh_token = 'refresh-token-0'
        self.renewals = 0

        request_patch = patch.object(requests.Session, 'request', side_effect=self._token_endpoint)
        request_patch.start()
        self.addCleanup(request_patch.stop)

    def _token_endpoint(self, _method, _url, **kwargs):
        response = Mock()
        if kwargs['data']['refresh_token'] != self.valid_refresh_token:
            response.status_code = 400
            response.json.return_value = {'error': 'invalid_grant'}
            return response

        self.renewals += 1
        self.valid_refresh_token = f'refresh-token-{self.renewals}'
        response.status_code = 200
        response.json.return_value = {
            'access_token': f'access-token-{self.renewals}',
            'token_type': 'Bearer',
            'expires_in': 3600,
            'refresh_token': self.valid_refresh_token,
        }
        return response

    def test_renewed_token_is_restored_after_restart(self):
        ViCareBrowserOAuthManager('client_id', self.token_file).renewToken()

        restarted = ViCareBrowserOAuthManager('client_id', self.token_file)

        self.assertEqual('access-token-1', restarted.oauth_session.token['access_token'])
        self.assertFalse(restarted.oauth_session.token.is_expired())

    def test_token_can_be_renewed_again_after_restart(self):
        ViCareBrowserOAuthManager('client_id', self.token_file).renewToken()

        restarted = ViCareBrowserOAuthManager('client_id', self.token_file)
        restarted.renewToken()

        self.assertEqual('access-token-2', restarted.oauth_session.token['access_token'])

    def test_renewed_token_is_used_if_it_cannot_be_stored(self):
        manager = ViCareBrowserOAuthManager('client_id', self.token_file)

        with patch('PyViCare.PyViCareBrowserOAuthManager.open_private_file', side_effect=PermissionError), \
                self.assertLogs('PyViCare.PyViCareBrowserOAuthManager', level='WARNING'):
            manager.renewToken()

        self.assertEqual('access-token-1', manager.oauth_session.token['access_token'])
