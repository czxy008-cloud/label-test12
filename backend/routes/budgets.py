from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from sqlalchemy import func, and_
from models import db, Budget, Category, Transaction
from routes import login_required, get_current_user_id

budgets_bp = Blueprint('budgets', __name__, url_prefix='/api/budgets')


@budgets_bp.route('', methods=['GET'])
@login_required
def get_budgets():
    user_id = get_current_user_id()
    year_month = request.args.get('year_month', '')
    category_id = request.args.get('category_id', type=int)

    query = Budget.query.filter_by(account_id=user_id)

    if year_month:
        query = query.filter_by(year_month=year_month)

    if category_id:
        query = query.filter_by(category_id=category_id)

    query = query.order_by(Budget.year_month.desc(), Budget.created_at.desc())

    budgets = query.all()

    return jsonify([b.to_dict() for b in budgets]), 200


@budgets_bp.route('/<int:budget_id>', methods=['GET'])
@login_required
def get_budget(budget_id):
    user_id = get_current_user_id()
    budget = Budget.query.filter_by(
        id=budget_id,
        account_id=user_id
    ).first()

    if not budget:
        return jsonify({'error': '预算记录不存在'}), 404

    return jsonify(budget.to_dict()), 200


@budgets_bp.route('', methods=['POST'])
@login_required
def create_budget():
    data = request.get_json()
    user_id = get_current_user_id()

    category_id = data.get('category_id', type=int)
    year_month = data.get('year_month', '').strip()
    budget_amount = data.get('budget_amount', type=float)

    if not category_id or not year_month or budget_amount is None:
        return jsonify({'error': '请填写完整信息'}), 400

    if budget_amount < 0:
        return jsonify({'error': '预算金额不能为负数'}), 400

    try:
        datetime.strptime(year_month, '%Y-%m')
    except ValueError:
        return jsonify({'error': '年月格式错误，应为YYYY-MM'}), 400

    category = Category.query.filter(
        Category.id == category_id,
        (Category.account_id == user_id) | (Category.account_id.is_(None))
    ).first()

    if not category:
        return jsonify({'error': '分类不存在'}), 400

    if category.type != 'expense':
        return jsonify({'error': '只能为支出分类设置预算'}), 400

    existing = Budget.query.filter_by(
        account_id=user_id,
        category_id=category_id,
        year_month=year_month
    ).first()

    if existing:
        return jsonify({'error': '该分类本月已有预算记录'}), 400

    budget = Budget(
        account_id=user_id,
        category_id=category_id,
        year_month=year_month,
        budget_amount=budget_amount
    )
    db.session.add(budget)
    db.session.commit()

    return jsonify(budget.to_dict()), 201


@budgets_bp.route('/<int:budget_id>', methods=['PUT'])
@login_required
def update_budget(budget_id):
    user_id = get_current_user_id()
    budget = Budget.query.filter_by(
        id=budget_id,
        account_id=user_id
    ).first()

    if not budget:
        return jsonify({'error': '预算记录不存在'}), 404

    data = request.get_json()

    if 'budget_amount' in data:
        budget_amount = data['budget_amount']
        if budget_amount < 0:
            return jsonify({'error': '预算金额不能为负数'}), 400
        budget.budget_amount = budget_amount

    if 'category_id' in data:
        category_id = data['category_id']
        category = Category.query.filter(
            Category.id == category_id,
            (Category.account_id == user_id) | (Category.account_id.is_(None))
        ).first()
        if not category:
            return jsonify({'error': '分类不存在'}), 400
        if category.type != 'expense':
            return jsonify({'error': '只能为支出分类设置预算'}), 400

        existing = Budget.query.filter_by(
            account_id=user_id,
            category_id=category_id,
            year_month=budget.year_month
        ).filter(Budget.id != budget_id).first()

        if existing:
            return jsonify({'error': '该分类本月已有预算记录'}), 400

        budget.category_id = category_id

    if 'year_month' in data:
        year_month = data['year_month'].strip()
        try:
            datetime.strptime(year_month, '%Y-%m')
        except ValueError:
            return jsonify({'error': '年月格式错误，应为YYYY-MM'}), 400

        existing = Budget.query.filter_by(
            account_id=user_id,
            category_id=budget.category_id,
            year_month=year_month
        ).filter(Budget.id != budget_id).first()

        if existing:
            return jsonify({'error': '该分类本月已有预算记录'}), 400

        budget.year_month = year_month

    db.session.commit()
    return jsonify(budget.to_dict()), 200


@budgets_bp.route('/<int:budget_id>', methods=['DELETE'])
@login_required
def delete_budget(budget_id):
    user_id = get_current_user_id()
    budget = Budget.query.filter_by(
        id=budget_id,
        account_id=user_id
    ).first()

    if not budget:
        return jsonify({'error': '预算记录不存在'}), 404

    db.session.delete(budget)
    db.session.commit()
    return jsonify({'message': '删除成功'}), 200


@budgets_bp.route('/copy-previous', methods=['POST'])
@login_required
def copy_previous_month():
    user_id = get_current_user_id()
    data = request.get_json() or {}
    target_year_month = data.get('year_month', '').strip()

    if not target_year_month:
        today = datetime.now().date()
        target_year_month = today.strftime('%Y-%m')

    try:
        target_dt = datetime.strptime(target_year_month, '%Y-%m')
    except ValueError:
        return jsonify({'error': '年月格式错误，应为YYYY-MM'}), 400

    if target_dt.month == 1:
        prev_year = target_dt.year - 1
        prev_month = 12
    else:
        prev_year = target_dt.year
        prev_month = target_dt.month - 1

    prev_year_month = f'{prev_year:04d}-{prev_month:02d}'

    prev_budgets = Budget.query.filter_by(
        account_id=user_id,
        year_month=prev_year_month
    ).all()

    if not prev_budgets:
        return jsonify({'message': '上月没有预算记录', 'copied_count': 0}), 200

    existing_target = Budget.query.filter_by(
        account_id=user_id,
        year_month=target_year_month
    ).all()

    existing_category_ids = {b.category_id for b in existing_target}

    copied_count = 0
    for budget in prev_budgets:
        if budget.category_id in existing_category_ids:
            continue

        new_budget = Budget(
            account_id=user_id,
            category_id=budget.category_id,
            year_month=target_year_month,
            budget_amount=budget.budget_amount
        )
        db.session.add(new_budget)
        copied_count += 1

    db.session.commit()

    return jsonify({
        'message': f'成功复制 {copied_count} 条预算',
        'copied_count': copied_count,
        'source_month': prev_year_month,
        'target_month': target_year_month
    }), 200


@budgets_bp.route('/comparison', methods=['GET'])
@login_required
def get_budget_comparison():
    user_id = get_current_user_id()
    date_str = request.args.get('date', '')

    if date_str:
        try:
            ref_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            ref_date = datetime.now().date()
    else:
        ref_date = datetime.now().date()

    year_month = ref_date.strftime('%Y-%m')
    start_date = ref_date.replace(day=1)
    if start_date.month == 12:
        end_date = start_date.replace(year=start_date.year + 1, month=1) - timedelta(days=1)
    else:
        end_date = start_date.replace(month=start_date.month + 1) - timedelta(days=1)

    budgets = Budget.query.filter_by(
        account_id=user_id,
        year_month=year_month
    ).all()

    if not budgets:
        return jsonify({
            'year_month': year_month,
            'total_budget': 0,
            'total_actual': 0,
            'execution_rate': 0,
            'items': [],
            'over_budget_items': []
        }), 200

    budget_category_ids = [b.category_id for b in budgets]

    actual_expenses = db.session.query(
        Transaction.category_id,
        func.coalesce(func.sum(Transaction.amount), 0).label('total')
    ).filter(
        Transaction.account_id == user_id,
        Transaction.type == 'expense',
        Transaction.category_id.in_(budget_category_ids),
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).group_by(Transaction.category_id).all()

    actual_map = {row.category_id: float(row.total) for row in actual_expenses}

    items = []
    over_budget_items = []
    total_budget = 0
    total_actual = 0

    for budget in budgets:
        category = Category.query.get(budget.category_id)
        actual = actual_map.get(budget.category_id, 0)
        total_budget += float(budget.budget_amount)
        total_actual += actual

        item = {
            'category_id': budget.category_id,
            'category_name': category.name if category else '未知分类',
            'category_icon': category.icon if category else '📦',
            'budget_amount': float(budget.budget_amount),
            'actual_amount': actual,
            'remaining': float(budget.budget_amount) - actual,
            'is_over_budget': actual > float(budget.budget_amount),
            'over_amount': max(0, actual - float(budget.budget_amount)),
            'over_percentage': round(max(0, (actual - float(budget.budget_amount)) / float(budget.budget_amount) * 100), 2) if float(budget.budget_amount) > 0 else 0
        }
        items.append(item)

        if actual > float(budget.budget_amount):
            over_budget_items.append(item)

    items.sort(key=lambda x: x['actual_amount'], reverse=True)
    over_budget_items.sort(key=lambda x: x['over_amount'], reverse=True)

    execution_rate = round((total_actual / total_budget * 100), 2) if total_budget > 0 else 0

    return jsonify({
        'year_month': year_month,
        'total_budget': round(total_budget, 2),
        'total_actual': round(total_actual, 2),
        'execution_rate': execution_rate,
        'items': items,
        'over_budget_items': over_budget_items
    }), 200