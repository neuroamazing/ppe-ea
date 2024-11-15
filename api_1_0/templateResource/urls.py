#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Api

from . import template_blueprint
from api_1_0.templateResource.templateResource import TemplateResource
from api_1_0.templateResource.templateOtherResource import TemplateOtherResource

api = Api(template_blueprint)

api.add_resource(TemplateResource, '/template/<template_id>', '/template', endpoint='Template')

