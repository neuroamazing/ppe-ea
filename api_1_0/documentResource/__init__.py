#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask import Blueprint

document_blueprint = Blueprint('document', __name__)

from . import urls
