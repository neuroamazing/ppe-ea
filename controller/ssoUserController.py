#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.sso_user import SsoUser
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings
from utils.rsa_encryption_decryption import RSAEncryptionDecryption


class SsoUserController(SsoUser):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        user_id = GenerateID.create_random_id()

        try:
            model = SsoUser(
                user_id=user_id,
                role_id=kwargs.get('role_id'),
                account=kwargs.get('account'),
                password=RSAEncryptionDecryption.encrypt(kwargs.get('password')),
                user_name=kwargs.get('user_name'),
                email=kwargs.get('email'),
                phone=RSAEncryptionDecryption.encrypt(kwargs.get('phone')) if kwargs.get('phone') else None,
                valid_type=kwargs.get('valid_type'),
                user_type=kwargs.get('user_type'),
                open_id=kwargs.get('open_id'),
                head_pic=kwargs.get('head_pic'),
                status=kwargs.get('status'),
                create_time=kwargs.get('create_time'),
                update_time=kwargs.get('update_time'),

            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'user_id': model.user_id,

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
            if kwargs.get('user_id'):
                filter_list.append(cls.user_id == kwargs['user_id'])
            else:
                if kwargs.get('account'):
                    filter_list.append(cls.account == kwargs.get('account'))
                if kwargs.get('status'):
                    filter_list.append(cls.status == kwargs.get('status'))

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))

            sso_user_info = db.session.query(cls).filter(*filter_list)

            count = sso_user_info.count()
            pages = math.ceil(count / size)
            sso_user_info = sso_user_info.limit(size).offset((page - 1) * size).all()

            results = commons.query_to_dict(sso_user_info)
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'totalCount': count, 'totalPage': pages,
                    'data': results}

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
            if kwargs.get('user_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('user_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.user_id == primary_key)
                filter_list.append(or_(*primary_key_list))

            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'user_id': []
            }
            for query_model in res.all():
                results['user_id'].append(query_model.user_id)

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
            if kwargs.get('password'):
                kwargs['password'] = RSAEncryptionDecryption.encrypt(kwargs['password'])
            if kwargs.get('phone'):
                kwargs['phone'] = RSAEncryptionDecryption.encrypt(kwargs['phone'])

            filter_list = [cls.is_deleted == 0, cls.user_id == kwargs.get('user_id')]

            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'user_id': res.first().user_id,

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
        param_list = kwargs.get('SsoUserList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            user_id = GenerateID.create_random_id()

            model = SsoUser(
                user_id=user_id,
                role_id=param_dict.get('role_id'),
                account=param_dict.get('account'),
                password=RSAEncryptionDecryption.encrypt(param_dict.get('password')),
                user_name=kwargs.get('user_name'),
                email=kwargs.get('email'),
                phone=RSAEncryptionDecryption.encrypt(param_dict.get('phone')),
                valid_type=param_dict.get('valid_type'),
                user_type=param_dict.get('user_type'),
                open_id=param_dict.get('open_id'),
                head_pic=param_dict.get('head_pic'),
                status=param_dict.get('status'),
                create_time=param_dict.get('create_time'),
                update_time=param_dict.get('update_time'),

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
                added_record['user_id'] = model.user_id

                results['added_records'].append(added_record)

            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}

        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
