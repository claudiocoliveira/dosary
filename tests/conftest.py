import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from support import USERS, Harness
from homeassistant.util import dt as dt_util
from dosary import api

@pytest.fixture
def ha(tmp_path):
    h = Harness(tmp_path)
    yield h
    h.loop.close()


@pytest.fixture
def engine_ha(tmp_path):
    h = Harness(tmp_path, real_engine=True)
    yield h
    dt_util.set_now(None)
    h.loop.close()


@pytest.fixture
def users():
    return {u.name: u for u in USERS}


@pytest.fixture
def views():
    return api
