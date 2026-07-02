#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

pptbase_blueprint = Blueprint('pptBase', __name__)

from . import urls
