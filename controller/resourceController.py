#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.resource import Resource
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class ResourceController(Resource):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        resource_id = GenerateID.create_random_id()
        
        try:
            model = Resource(
                resource_id=resource_id,
                user_id=kwargs.get('user_id'),
                location=kwargs.get('location'),
                resource_type=kwargs.get('resource_type'),
                create_time=kwargs.get('create_time'),
                
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'resource_id': model.resource_id,
                
            }
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # get
    @classmethod
    def get(cls, **kwargs):
        try:
            filter_list = [cls.is_deleted == 0]
            if kwargs.get('resource_id'):
                filter_list.append(cls.resource_id == kwargs['resource_id'])
            else:
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                if kwargs.get('location'):
                    filter_list.append(cls.location == kwargs.get('location'))
                if kwargs.get('resource_type') is not None:
                    filter_list.append(cls.resource_type == kwargs.get('resource_type'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            resource_info = db.session.query(cls).filter(*filter_list)
            
            count = resource_info.count()
            pages = math.ceil(count / size)
            resource_info = resource_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(resource_info)
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'totalCount': count, 'totalPage': pages, 'data': results}
            
        except Exception as e:
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # delete
    @classmethod
    def delete(cls, **kwargs):
        try:
            filter_list = [cls.is_deleted == 0]
            if kwargs.get('resource_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('resource_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.resource_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                if kwargs.get('location'):
                    filter_list.append(cls.location == kwargs.get('location'))
                if kwargs.get('resource_type') is not None:
                    filter_list.append(cls.resource_type == kwargs.get('resource_type'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'resource_id': []
            }
            for query_model in res.all():
                results['resource_id'].append(query_model.resource_id)

            res.update({'is_deleted': 1})
            db.session.commit()

            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}

        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
    
    # update
    @classmethod
    def update(cls, **kwargs):
        try:
            
            
            filter_list = [cls.is_deleted == 0]
            filter_list.append(cls.resource_id == kwargs.get('resource_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'resource_id': res.first().resource_id,
                
                }
                
                res.update(kwargs)
                db.session.commit()
            else:
                results = {
                    'error': 'data dose not exist'
                }

            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}

        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # batch add
    @classmethod
    def add_list(cls, **kwargs):
        param_list = kwargs.get('ResourceList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            resource_id = GenerateID.create_random_id()
            
            model = Resource(
                resource_id=resource_id,
                user_id=param_dict.get('user_id'),
                location=param_dict.get('location'),
                resource_type=param_dict.get('resource_type'),
                create_time=param_dict.get('create_time'),
                
            )
            model_list.append(model)
        
        try:
            db.session.add_all(model_list)
            db.session.commit()
            results = {
                'added_records': [],
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            for model in model_list:
                added_record = {}
                added_record['resource_id'] = model.resource_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
