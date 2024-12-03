#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Api

from . import apikey_blueprint
from api_1_0.apiKeyResource.apiKeyResource import ApiKeyResource
from api_1_0.apiKeyResource.apiKeyOtherResource import ApiKeyOtherResource

api = Api(apikey_blueprint)

api.add_resource(ApiKeyResource, '/apiKey/<key_id>', '/apiKey', endpoint='ApiKey')

