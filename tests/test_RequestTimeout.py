import json
import os
import pickle
import shutil
import socket
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

import requests

from PyViCare.PyViCareBrowserOAuthManager import ViCareBrowserOAuthManager
from PyViCare.PyViCareOAuthManager import ViCareOAuthManager
from PyViCare.PyViCareUtils import PyViCareInternalServerError

MODULES = [
    'PyViCare.PyViCareAbstractOAuthManager',
    'PyViCare.PyViCareOAuthManager',
    'PyViCare.PyViCareBrowserOAuthManager',
]


class RequestTimeoutTest(unittest.TestCase):
    """Runs the requests against a server that accepts connections but never answers."""

    def setUp(self):
        server = socket.create_server(('127.0.0.1', 0))
        self.addCleanup(server.close)
        url = f'http://127.0.0.1:{server.getsockname()[1]}'

        temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp_dir)
        self.token_file = os.path.join(temp_dir, 'token')

        for module in MODULES:
            self._patch(f'{module}.REQUEST_TIMEOUT', 0.2)
        for name in ('API_BASE_URL', 'TOKEN_URL'):
            self._patch(f'{MODULES[0]}.{name}', url)
        for module in MODULES[1:]:
            self._patch(f'{module}.TOKEN_URL', url)
            self._patch(f'{module}.AUTHORIZE_URL', url)

        env = patch.dict(os.environ, {'AUTHLIB_INSECURE_TRANSPORT': '1'})
        env.start()
        self.addCleanup(env.stop)

    def _patch(self, target, value):
        patcher = patch(target, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _token(self, expired):
        return {
            'access_token': 'access-token',
            'refresh_token': 'refresh-token',
            'token_type': 'Bearer',
            'expires_at': 1 if expired else int(time.time()) + 3600,
        }

    def _browser_manager(self, expired):
        with open(self.token_file, mode='w') as json_file:
            json.dump(self._token(expired), json_file)
        return ViCareBrowserOAuthManager('client_id', self.token_file)

    def _password_manager(self, expired):
        with open(self.token_file, mode='wb') as binary_file:
            pickle.dump(self._token(expired), binary_file)
        return ViCareOAuthManager('user', 'password', 'client_id', self.token_file)

    def _run_until_timeout(self, request):
        errors = []

        def run():
            try:
                request()
            except (PyViCareInternalServerError, requests.RequestException) as e:
                errors.append(e)

        # in a thread, so that a missing timeout fails the test instead of blocking it
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        thread.join(10)

        self.assertFalse(thread.is_alive(), 'the request has no timeout')
        return errors[0]

    def _assert_times_out(self, request):
        error = self._run_until_timeout(request)
        self.assertIsInstance(error, PyViCareInternalServerError)
        self.assertIn('timed out', error.message)

    def test_get(self):
        manager = self._browser_manager(expired=False)
        self._assert_times_out(lambda: manager.get('/'))

    def test_post(self):
        manager = self._browser_manager(expired=False)
        self._assert_times_out(lambda: manager.post('/', '{}'))

    def test_token_renewal_with_refresh_token(self):
        manager = self._browser_manager(expired=True)
        self._assert_times_out(lambda: manager.get('/'))

    def test_token_renewal_with_password(self):
        manager = self._password_manager(expired=True)
        self._assert_times_out(lambda: manager.get('/'))

    def test_token_exchange_of_password_login(self):
        redirect = Mock(status_code=302, headers={'Location': 'vicare://oauth-callback/everest?code=code'})
        self._patch(f'{MODULES[1]}.requests.post', Mock(return_value=redirect))

        error = self._run_until_timeout(
            lambda: ViCareOAuthManager('user', 'password', 'client_id', self.token_file))
        self.assertIsInstance(error, requests.Timeout)

    def test_token_exchange_of_browser_login(self):
        self._patch(f'{MODULES[2]}.webbrowser.open', Mock())
        self._patch(f'{MODULES[2]}.HTTPServer', lambda _, handler: Mock(handle_request=handler))
        self._patch(f'{MODULES[2]}.ViCareBrowserOAuthManager.Serv', lambda callback: callback('/?code=code'))

        error = self._run_until_timeout(
            lambda: ViCareBrowserOAuthManager('client_id', self.token_file))
        self.assertIsInstance(error, requests.Timeout)
