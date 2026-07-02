#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.api_key import ApiKey
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings
from utils.rsa_encryption_decryption import RSAEncryptionDecryption


class ApiKeyController(ApiKey):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        key_id = GenerateID.create_random_id()
        
        try:
            model = ApiKey(
                key_id=key_id,
                user_id=kwargs.get('user_id'),
                content=RSAEncryptionDecryption.encrypt(kwargs.get('content')) if kwargs.get('content') else None,
                settings=kwargs.get('settings'),
                chat_model=kwargs.get('chat_model'),
                update_time=kwargs.get('update_time'),
                create_time=kwargs.get('create_time'),
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'key_id': model.key_id,
                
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
            if kwargs.get('key_id'):
                filter_list.append(cls.key_id == kwargs['key_id'])
            else:
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            api_key_info = db.session.query(cls).filter(*filter_list)
            
            count = api_key_info.count()
            pages = math.ceil(count / size)
            api_key_info = api_key_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(api_key_info)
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
            if kwargs.get('key_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('key_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.key_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))

                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'key_id': []
            }
            for query_model in res.all():
                results['key_id'].append(query_model.key_id)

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
            if kwargs.get('content'):
                kwargs['content'] = RSAEncryptionDecryption.encrypt(kwargs['content'])
            
            
            filter_list = [cls.is_deleted == 0]
            filter_list.append(cls.key_id == kwargs.get('key_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'key_id': res.first().key_id,
                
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
        param_list = kwargs.get('ApiKeyList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            key_id = GenerateID.create_random_id()
            
            model = ApiKey(
                key_id=key_id,
                user_id=param_dict.get('user_id'),
                content=RSAEncryptionDecryption.encrypt(param_dict.get('content')),
                chat_model=param_dict.get('chat_model'),
                settings=param_dict.get('settings'),
                update_time=param_dict.get('update_time'),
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
                added_record['key_id'] = model.key_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
