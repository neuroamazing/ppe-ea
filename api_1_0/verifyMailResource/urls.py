#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Api

from . import verifymail_blueprint
from api_1_0.verifyMailResource.verifyMailResource import VerifyMailResource
from api_1_0.verifyMailResource.verifyMailOtherResource import VerifyMailOtherResource

api = Api(verifymail_blueprint)

api.add_resource(VerifyMailResource, '/verifyMail/<mail_verify_id>', '/verifyMail', endpoint='VerifyMail')

