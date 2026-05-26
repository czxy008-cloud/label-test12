from flask import Blueprint, request, jsonify
from models import db, Category
from routes import login_required, get_current_user_id

categories_bp = Blueprint('categories', __name__, url_prefix='/api/categories')


@categories_bp.route('', methods=['GET'])
@login_required
def get_categories():
    category_type = request.args.get('type', '')
    user_id = get_current_user_id()

    query = Category.query.filter(
        (Category.account_id == user_id) | (Category.account_id.is_(None))
    )

    if category_type in ('income', 'expense'):
        query = query.filter_by(type=category_type)

    categories = query.order_by(Category.sort_order, Category.id).all()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.route('', methods=['POST'])
@login_required
def create_category():
    data = request.get_json()
    name = data.get('name', '').strip()
    category_type = data.get('type', '')
    icon = data.get('icon', 'folder')

    if not name or not category_type:
        return jsonify({'error': '分类名称和类型不能为空'}), 400

    if category_type not in ('income', 'expense'):
        return jsonify({'error': '无效的分类类型'}), 400

    user_id = get_current_user_id()

    existing = Category.query.filter_by(
        account_id=user_id,
        name=name,
        type=category_type
    ).first()
    if existing:
        return jsonify({'error': '该分类已存在'}), 409

    category = Category(
        account_id=user_id,
        name=name,
        type=category_type,
        icon=icon
    )
    db.session.add(category)
    db.session.commit()

    return jsonify(category.to_dict()), 201


@categories_bp.route('/<int:category_id>', methods=['PUT'])
@login_required
def update_category(category_id):
    user_id = get_current_user_id()
    category = Category.query.filter_by(
        id=category_id,
        account_id=user_id
    ).first()

    if not category:
        return jsonify({'error': '分类不存在或无权限修改'}), 404

    if category.is_default:
        return jsonify({'error': '默认分类不可修改'}), 403

    data = request.get_json()
    if 'name' in data:
        category.name = data['name'].strip()
    if 'icon' in data:
        category.icon = data['icon']

    db.session.commit()
    return jsonify(category.to_dict()), 200


@categories_bp.route('/<int:category_id>', methods=['DELETE'])
@login_required
def delete_category(category_id):
    user_id = get_current_user_id()
    category = Category.query.filter_by(
        id=category_id,
        account_id=user_id
    ).first()

    if not category:
        return jsonify({'error': '分类不存在或无权限删除'}), 404

    if category.transactions:
        return jsonify({'error': '该分类下存在交易记录，无法删除'}), 400

    if category.budgets:
        return jsonify({'error': '该分类下存在预算记录，无法删除'}), 400

    db.session.delete(category)
    db.session.commit()
    return jsonify({'message': '删除成功'}), 200
