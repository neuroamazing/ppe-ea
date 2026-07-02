#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

verifycode_blueprint = Blueprint('verifyCode', __name__)

from . import urls
