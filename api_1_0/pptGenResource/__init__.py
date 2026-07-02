#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

pptgen_blueprint = Blueprint('pptGen', __name__)

from . import urls
