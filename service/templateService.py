#!/usr/bin/env python
# -*- coding:utf-8 -*-
import os
import uuid
from datetime import datetime
from typing import Dict

from werkzeug.datastructures import FileStorage

from controller.templateController import TemplateController
from models import db
from models.template import Template
from utils.loggings import loggings
from utils.generate_id import GenerateID
from utils.response_code import RET


class TemplateService(TemplateController):
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'resource')
    # 定义相对路径的uploads目录
    upload_base = os.path.join('uploads', 'templates')

    @classmethod
    def add_ppt_template(cls, **kwargs: dict) -> dict:
        """
        添加 PPT 模板
        :param kwargs: 包含 user_id, template_name, file, cover_pic（可选）的参数字典
        :return: 结果字典
        """
        try:
            user_id = kwargs.get('user_id')
            template_name = kwargs.get('template_name')
            ppt_file: FileStorage = kwargs.get('file')
            cover_pic: str = kwargs.get('cover_pic', "")

            if not user_id or not template_name or not ppt_file:
                return {'code': RET.PARAMERR, 'message': "缺少必要参数", 'data': {}}

            # 创建目录
            user_template_dir = os.path.join(cls.upload_base, str(user_id))
            os.makedirs(user_template_dir, exist_ok=True)

            # 生成唯一模板ID及保存路径
            template_id = GenerateID.create_random_id()
            relative_path = os.path.join(user_template_dir, f"{template_id}.pptx")
            ppt_file.save(relative_path)

            # 插入数据库记录
            new_template = Template(
                template_id=template_id,
                user_id=user_id,
                cover_pic=cover_pic,
                location=relative_path,  # 相对路径存储
                is_system=0,
                is_deleted=0,
            )
            db.session.add(new_template)
            db.session.commit()

            return {'code': RET.OK, 'message': "模板添加成功", 'data': {'template_id': template_id}}

        except Exception as e:
            loggings.exception(f"Error in add_ppt_template: {e}")
            db.session.rollback()
            return {'code': RET.SYSERR, 'message': "系统异常，请稍后再试", 'data': {'error': str(e)}}

    @classmethod
    def update_ppt_template(cls, **kwargs: dict) -> dict:
        """
        更新 PPT 模板
        :param kwargs: 包含 user_id, template_id, template_name, file, cover_pic（可选）的参数字典
        :return: 结果字典
        """
        try:
            user_id = kwargs.get('user_id')
            template_id = kwargs.get('template_id')
            template_name = kwargs.get('template_name')
            ppt_file: FileStorage = kwargs.get('file')
            cover_pic: str = kwargs.get('cover_pic', "")

            if not user_id or not template_id or not template_name or not ppt_file:
                return {'code': RET.PARAMERR, 'message': "缺少必要参数", 'data': {}}

            # 查询数据库中是否存在模板
            existing_template = Template.query.filter_by(
                user_id=user_id,
                template_id=template_id,
                is_deleted=0
            ).first()
            if not existing_template:
                return {'code': RET.NODATA, 'message': "模板不存在或已删除", 'data': {}}

            # 更新PPT文件
            user_template_dir = os.path.join(cls.upload_base, str(user_id))
            os.makedirs(user_template_dir, exist_ok=True)
            relative_path = os.path.join(user_template_dir, f"{template_id}.pptx")
            ppt_file.save(relative_path)

            # 更新数据库记录
            existing_template.template_name = template_name
            existing_template.location = relative_path  # 相对路径
            if cover_pic:
                existing_template.cover_pic = cover_pic
            existing_template.create_time = datetime.now()

            db.session.commit()
            return {'code': RET.OK, 'message': "模板更新成功", 'data': {'template_id': template_id}}

        except Exception as e:
            loggings.exception(f"Error in update_ppt_template: {e}")
            db.session.rollback()
            return {'code': RET.SYSERR, 'message': "系统异常，请稍后再试", 'data': {'error': str(e)}}

    @classmethod
    def look_ppt_templates(cls, **kwargs: dict) -> dict:
        """
        查看 PPT 模板
        :param kwargs: 包含 user_id, page, per_page 的参数字典
        :return: 结果字典
        """
        try:
            user_id = kwargs.get('user_id')
            page = int(kwargs.get('page', 1))  # 默认第1页
            per_page = int(kwargs.get('per_page', 10))  # 默认每页10条

            if not user_id:
                return {'code': RET.PARAMERR, 'message': "缺少 user_id 参数", 'data': {}}

            # 查询用户模板和系统模板（未删除）
            query = Template.query.filter(
                db.or_(
                    Template.user_id == user_id,
                    Template.is_system == 1
                ),
                Template.is_deleted == 0
            )

            # 分页
            paginated_result = query.paginate(page=page, per_page=per_page, error_out=False)
            templates = paginated_result.items

            # 构造模板数据
            template_list = []
            for tpl in templates:
                # 从路径提取模板名称，确保兼容路径格式
                template_name = os.path.basename(tpl.location).replace('.pptx', '')

                # 添加模板数据到列表
                template_list.append({
                    "template_id": tpl.template_id,
                    "template_name": template_name,
                    "user_id": tpl.user_id,
                    "cover_pic": tpl.cover_pic,
                    "location": tpl.location,  # 返回相对路径
                    "is_system": tpl.is_system,
                })

            # 返回结果
            return {
                'code': RET.OK,
                'message': "查询成功",
                'data': {
                    "templates": template_list,
                    "page": paginated_result.page,
                    "total_pages": paginated_result.pages,
                    "total_items": paginated_result.total
                }
            }
        except Exception as e:
            loggings.exception(1, f"Error fetching resources: {e}")
            return {'code': RET.DATAERR, 'message': "系统异常，请稍后再试", 'data': {'error': str(e)}}
