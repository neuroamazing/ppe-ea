#!/usr/bin/env python
# -*- coding:utf-8 -*-
import os
import shutil
import uuid
import logging
from datetime import datetime
from typing import List

from werkzeug.datastructures import FileStorage

from models import db
from utils import commons
from utils.generate_id import GenerateID
from sqlalchemy import create_engine
from models.template import Template
from utils.loggings import loggings
from utils.response_code import RET, error_map_EN
from controller.templateController import TemplateController


class TemplateService(TemplateController):
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads','templates')

    @classmethod
    def add_ppt_template(cls, **kwargs: dict) -> dict:
        """
        添加 PPT 模板
        :param kwargs: 参数字典，包含 user_id, template_name, file, cover_pic（可选）
        :return: 结果字典
        """
        try:
            user_id = kwargs.get('user_id')
            template_name = kwargs.get('template_name')
            ppt_file: FileStorage = kwargs.get('file')
            cover_pic: str = kwargs.get('cover_pic', "")

            if not user_id or not template_name or not ppt_file:
                return {'code': RET.PARAMERR, 'message': "缺少必要参数", 'data': {}}

            # 创建目录结构
            user_template_dir = os.path.join(cls.upload_dir, str(user_id))
            os.makedirs(user_template_dir, exist_ok=True)

            # 保存 PPT 文件
            template_id = GenerateID.create_random_id()  # 生成唯一 ID
            ppt_path = os.path.join(user_template_dir, f"{template_id}.pptx")
            ppt_file.save(ppt_path)

            # 保存封面图片路径
            cover_pic_path = cover_pic

            # 数据库插入记录
            new_template = Template(
                template_id=template_id,
                user_id=user_id,
                cover_pic=cover_pic_path,
                location=ppt_path,
                is_system=0,  # 用户模板
                is_deleted=0,  # 未删除
                create_time=datetime.datetime.now()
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
        :param kwargs: 参数字典，包含 user_id, template_id, template_name, file, cover_pic（可选）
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

            # 查询数据库中的模板记录
            existing_template = Template.query.filter_by(user_id=user_id, template_id=template_id, is_deleted=0).first()
            if not existing_template:
                return {'code': RET.NODATA, 'message': "模板不存在或已删除", 'data': {}}

            # 更新文件路径
            user_template_dir = os.path.join(cls.upload_dir, str(user_id))
            os.makedirs(user_template_dir, exist_ok=True)

            ppt_path = os.path.join(user_template_dir, f"{template_id}.pptx")
            ppt_file.save(ppt_path)

            # 更新数据库记录
            existing_template.template_name = template_name
            existing_template.location = ppt_path
            if cover_pic:
                existing_template.cover_pic = cover_pic
            existing_template.create_time = datetime.datetime.now()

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
        :param kwargs: 参数字典，包含 user_id, page, per_page
        :return: 结果字典
        """
        try:
            user_id = kwargs.get('user_id')
            page = int(kwargs.get('page', 1))
            per_page = int(kwargs.get('per_page', 10))

            if not user_id:
                return {'code': RET.PARAMERR, 'message': "缺少 user_id 参数", 'data': {}}

            # 查询用户自己的模板和系统模板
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

            # 格式化结果
            template_list = [
                {
                    "template_id": tpl.template_id,
                    "template_name": tpl.location.split('/')[-1].replace('.pptx', ''),  # 从文件路径提取文件名
                    "user_id": tpl.user_id,
                    "cover_pic": tpl.cover_pic,
                    "location": tpl.location,
                    "is_system": tpl.is_system,
                    "create_time": tpl.create_time.strftime('%Y-%m-%d %H:%M:%S')
                }
                for tpl in templates
            ]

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
            db.session.rollback()
            return {'code': RET.SYSERR, 'message': "系统异常，请稍后再试", 'data': {'error': str(e)}}