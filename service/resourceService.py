#!/usr/bin/env python
# -*- coding:utf-8 -*-
import os
import shutil
import uuid
import logging
from datetime import datetime
from typing import List

from models import db
from utils.generate_id import GenerateID
from sqlalchemy import create_engine
from models.resource import Resource
from controller.resourceController import ResourceController
from utils.loggings import loggings
from utils.response_code import RET, error_map_EN

# 设置日志记录
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class ResourceService(ResourceController):
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')

    @classmethod
    def add_or_update_resource(cls, **kwargs: dict) -> dict:
        """
        添加或更新资源，若资源已存在则更新，若不存在则添加。
        :param user_id: 用户ID
        :param file: 上传的文件对象
        :return: 资源ID
        """
        user_id = kwargs.get('user_id')
        file = kwargs.get('file')
        resource_id = kwargs.get('resource_id')

        try:
            # 获取文件扩展名并确定资源类型
            file_extension = os.path.splitext(file.filename)[1].lower()
            resource_type = cls._get_resource_type(file_extension)

            # 生成文件的存储路径
            file_location = cls.get_file_location(user_id, file_extension)
            file.save(file_location)

            # 修改
            if resource_id:
                resource = cls.get(user_id=user_id, resource_id=resource_id)
                if resource['code'] != RET.OK:
                    return resource
                resource = resource['data']
                assert len(resource) == 1, "Resource error"

                res_update = cls.update({
                    'resource_id': resource_id,
                    'location': file_location,
                    'resource_type': resource_type})
                return res_update

            # 如果资源不存在，则生成新的资源ID
            resource_id = GenerateID.create_random_id()  # 使用 GenerateID 生成随机ID
            new_resource = Resource(
                resource_id=resource_id,
                user_id=user_id,
                location=file_location,
                resource_type=resource_type,
            )
            db.session.add(new_resource)
            db.session.commit()

            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': {'resource_id': resource_id}}

        except Exception as e:
            loggings.exception(f"Error adding or updating resource: {e}")
            return {'code': RET.DATAERR, 'message': error_map_EN[RET.DATAERR], 'data': {'error': str(e)}}

    @staticmethod
    def _get_existing_resource(user_id: str, resource_id: str) -> Resource:
        """
        查找已存在的资源（根据用户ID和文件路径）
        :param user_id: 用户ID
        :param resource_id: 文件路径
        :return: 如果资源存在则返回资源对象，否则返回None
        """
        session = ResourceService.Session()
        try:
            resource = session.query(Resource).filter_by(user_id=user_id, resource_id=resource_id, is_deleted=0).first()
            return resource
        except Exception as e:
            logger.error(f"Error checking if resource exists: {e}")
            raise e
        finally:
            session.close()

    @classmethod
    def _get_resource_type(cls, file_extension: str) -> int:
        """
        根据文件扩展名确定资源类型
        :param file_extension: 文件扩展名
        :return: 资源类型
        """
        image_types = ['.jpg', '.png', '.jpeg', '.gif']
        video_types = ['.mp4', '.avi', '.mov']

        if file_extension in image_types:
            return 1  # 图片类型
        elif file_extension in video_types:
            return 2  # 视频类型
        else:
            logger.error(f"Unsupported file type: {file_extension}")
            raise ValueError("Unsupported file type")

    @classmethod
    def get_file_location(cls, user_id, file_extension: str) -> str:
        """
        根据上传的文件生成存储路径
        :param file_extension: 文件扩展名
        :return: 文件的存储路径
        """
        # 使用当前时间戳来生成文件名
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        new_file_name = f"{timestamp}{file_extension}"
        file_location = os.path.join(cls.upload_dir, user_id, new_file_name)
        os.makedirs(os.path.join(cls.upload_dir, user_id), exist_ok=True)

        logger.info(f"Generated file location: {file_location}")
        return file_location

    @classmethod
    def delete_resource(cls, resource_id: str) -> bool:
        """
        删除资源，实际上将其标记为删除而不是物理删除
        :param resource_id: 资源ID
        :return: 是否删除成功
        """
        try:
            resource = db.session.query(Resource).filter_by(resource_id=resource_id).first()

            if not resource:
                logger.warning(f"Resource not found with ID: {resource_id}")
                return False

            resource.is_deleted = 1  # 标记为删除
            db.session.commit()
            logger.info(f"Resource with ID {resource_id} marked as deleted.")
            return True
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting resource: {e}")
            return False
        finally:
            db.session.close()