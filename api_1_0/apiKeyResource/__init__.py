#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

apikey_blueprint = Blueprint('apiKey', __name__)

from . import urls
