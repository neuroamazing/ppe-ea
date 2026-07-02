#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

template_blueprint = Blueprint('template', __name__)

from . import urls
