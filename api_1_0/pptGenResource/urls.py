#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Api

from . import pptgen_blueprint
from api_1_0.pptGenResource.pptGenResource import PptGenResource
from api_1_0.pptGenResource.pptGenOtherResource import PptGenOtherResource

api = Api(pptgen_blueprint)

api.add_resource(PptGenResource, '/pptGen/<gen_id>', '/pptGen', endpoint='PptGen')

