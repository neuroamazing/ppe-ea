#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Resource
from flask import Flask, request, jsonify
from service import resourceService

class ResourceOtherResource(Resource):
	@classmethod
	def upload_user(cls):
		file = request.files['file']  # 获取上传的文件
		user_id = request.form['user_id']  # 获取用户ID

		# 调用添加或更新资源方法
		resource_id, action = resourceService.add_or_update_resource(user_id, file)

		return jsonify({"resource_id": resource_id, "action": action})

	pass
