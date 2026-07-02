#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

verifymail_blueprint = Blueprint('verifyMail', __name__)

from . import urls
