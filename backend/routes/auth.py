from flask import Blueprint, request, jsonify, session
from models import db, Account

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    email = data.get('email', '').strip() or None
    nickname = data.get('nickname', '').strip() or None

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    if len(username) < 3:
        return jsonify({'error': '用户名至少需要3个字符'}), 400

    if len(password) < 6:
        return jsonify({'error': '密码至少需要6个字符'}), 400

    if Account.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 409

    account = Account(username=username, email=email, nickname=nickname)
    account.set_password(password)
    db.session.add(account)
    db.session.commit()

    return jsonify({
        'message': '注册成功',
        'user': account.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    account = Account.query.filter_by(username=username).first()

    if not account or not account.check_password(password):
        return jsonify({'error': '用户名或密码错误'}), 401

    session.clear()
    session['user_id'] = account.id
    session['username'] = account.username
    session.permanent = True

    return jsonify({
        'message': '登录成功',
        'user': account.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': '已退出登录'}), 200


@auth_bp.route('/status', methods=['GET'])
def status():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'logged_in': False}), 200

    account = Account.query.get(user_id)
    if not account:
        session.clear()
        return jsonify({'logged_in': False}), 200

    return jsonify({
        'logged_in': True,
        'user': account.to_dict()
    }), 200
