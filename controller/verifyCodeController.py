#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.verify_code import VerifyCode
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class VerifyCodeController(VerifyCode):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        verify_code_id = GenerateID.create_random_id()
        
        try:
            model = VerifyCode(
                verify_code_id=verify_code_id,
                verify_code=kwargs.get('verify_code'),
                create_time=kwargs.get('create_time'),
                
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'verify_code_id': model.verify_code_id,
                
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
            if kwargs.get('verify_code_id'):
                filter_list.append(cls.verify_code_id == kwargs['verify_code_id'])
            else:
                if kwargs.get('verify_code'):
                    filter_list.append(cls.verify_code == kwargs.get('verify_code'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            verify_code_info = db.session.query(cls).filter(*filter_list)
            
            count = verify_code_info.count()
            pages = math.ceil(count / size)
            verify_code_info = verify_code_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(verify_code_info)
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
            if kwargs.get('verify_code_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('verify_code_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.verify_code_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('verify_code'):
                    filter_list.append(cls.verify_code == kwargs.get('verify_code'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'verify_code_id': []
            }
            for query_model in res.all():
                results['verify_code_id'].append(query_model.verify_code_id)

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
            filter_list.append(cls.verify_code_id == kwargs.get('verify_code_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'verify_code_id': res.first().verify_code_id,
                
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
        param_list = kwargs.get('VerifyCodeList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            verify_code_id = GenerateID.create_random_id()
            
            model = VerifyCode(
                verify_code_id=verify_code_id,
                verify_code=param_dict.get('verify_code'),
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
                added_record['verify_code_id'] = model.verify_code_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
