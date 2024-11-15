#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

pptchat_blueprint = Blueprint('pptChat', __name__)

from . import urls
