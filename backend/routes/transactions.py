from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from sqlalchemy import func, and_, extract
from models import db, Transaction, Category
from routes import login_required, get_current_user_id

transactions_bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')


@transactions_bp.route('', methods=['GET'])
@login_required
def get_transactions():
    user_id = get_current_user_id()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_id = request.args.get('category_id', type=int)
    transaction_type = request.args.get('type', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    keyword = request.args.get('keyword', '').strip()

    query = Transaction.query.filter_by(account_id=user_id)

    if category_id:
        query = query.filter_by(category_id=category_id)

    if transaction_type in ('income', 'expense'):
        query = query.filter_by(type=transaction_type)

    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Transaction.transaction_date >= start)
        except ValueError:
            pass

    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Transaction.transaction_date <= end)
        except ValueError:
            pass

    if keyword:
        query = query.filter(Transaction.note.like(f'%{keyword}%'))

    query = query.order_by(Transaction.transaction_date.desc(), Transaction.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'items': [t.to_dict() for t in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@transactions_bp.route('/<int:transaction_id>', methods=['GET'])
@login_required
def get_transaction(transaction_id):
    user_id = get_current_user_id()
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        account_id=user_id
    ).first()

    if not transaction:
        return jsonify({'error': '记录不存在'}), 404

    return jsonify(transaction.to_dict()), 200


@transactions_bp.route('', methods=['POST'])
@login_required
def create_transaction():
    data = request.get_json()
    user_id = get_current_user_id()

    category_id = data.get('category_id', type=int)
    amount = data.get('amount', type=float)
    transaction_type = data.get('type', '')
    transaction_date = data.get('transaction_date', '')
    note = data.get('note', '').strip() or None

    if not category_id or not amount or not transaction_type or not transaction_date:
        return jsonify({'error': '请填写完整信息'}), 400

    if amount <= 0:
        return jsonify({'error': '金额必须大于0'}), 400

    if transaction_type not in ('income', 'expense'):
        return jsonify({'error': '无效的交易类型'}), 400

    category = Category.query.filter(
        Category.id == category_id,
        (Category.account_id == user_id) | (Category.account_id.is_(None))
    ).first()

    if not category:
        return jsonify({'error': '分类不存在'}), 400

    if category.type != transaction_type:
        return jsonify({'error': '分类类型与交易类型不匹配'}), 400

    try:
        date_obj = datetime.strptime(transaction_date, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': '日期格式错误'}), 400

    transaction = Transaction(
        account_id=user_id,
        category_id=category_id,
        amount=amount,
        type=transaction_type,
        transaction_date=date_obj,
        note=note
    )
    db.session.add(transaction)
    db.session.commit()

    return jsonify(transaction.to_dict()), 201


@transactions_bp.route('/<int:transaction_id>', methods=['PUT'])
@login_required
def update_transaction(transaction_id):
    user_id = get_current_user_id()
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        account_id=user_id
    ).first()

    if not transaction:
        return jsonify({'error': '记录不存在'}), 404

    data = request.get_json()

    if 'category_id' in data:
        category_id = data['category_id']
        category = Category.query.filter(
            Category.id == category_id,
            (Category.account_id == user_id) | (Category.account_id.is_(None))
        ).first()
        if not category:
            return jsonify({'error': '分类不存在'}), 400
        transaction.category_id = category_id
        transaction.type = category.type

    if 'amount' in data:
        amount = data['amount']
        if amount <= 0:
            return jsonify({'error': '金额必须大于0'}), 400
        transaction.amount = amount

    if 'transaction_date' in data:
        try:
            transaction.transaction_date = datetime.strptime(
                data['transaction_date'], '%Y-%m-%d'
            ).date()
        except ValueError:
            return jsonify({'error': '日期格式错误'}), 400

    if 'note' in data:
        transaction.note = data['note'].strip() or None

    db.session.commit()
    return jsonify(transaction.to_dict()), 200


@transactions_bp.route('/<int:transaction_id>', methods=['DELETE'])
@login_required
def delete_transaction(transaction_id):
    user_id = get_current_user_id()
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        account_id=user_id
    ).first()

    if not transaction:
        return jsonify({'error': '记录不存在'}), 404

    db.session.delete(transaction)
    db.session.commit()
    return jsonify({'message': '删除成功'}), 200


@transactions_bp.route('/summary', methods=['GET'])
@login_required
def get_summary():
    user_id = get_current_user_id()
    period = request.args.get('period', 'month')
    date_str = request.args.get('date', '')

    if date_str:
        try:
            ref_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            ref_date = datetime.now().date()
    else:
        ref_date = datetime.now().date()

    if period == 'month':
        start_date = ref_date.replace(day=1)
        if start_date.month == 12:
            end_date = start_date.replace(year=start_date.year + 1, month=1) - timedelta(days=1)
        else:
            end_date = start_date.replace(month=start_date.month + 1) - timedelta(days=1)
    elif period == 'year':
        start_date = ref_date.replace(month=1, day=1)
        end_date = ref_date.replace(month=12, day=31)
    else:
        start_date = ref_date - timedelta(days=6)
        end_date = ref_date

    income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.account_id == user_id,
        Transaction.type == 'income',
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).scalar()

    expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.account_id == user_id,
        Transaction.type == 'expense',
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).scalar()

    return jsonify({
        'income': float(income),
        'expense': float(expense),
        'balance': float(income - expense),
        'period': period,
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    }), 200


@transactions_bp.route('/monthly-trend', methods=['GET'])
@login_required
def get_monthly_trend():
    user_id = get_current_user_id()
    months = request.args.get('months', 6, type=int)
    months = max(1, min(months, 24))

    today = datetime.now().date()
    current_month_start = today.replace(day=1)

    earliest_month = current_month_start
    for _ in range(months - 1):
        if earliest_month.month == 1:
            earliest_month = earliest_month.replace(year=earliest_month.year - 1, month=12)
        else:
            earliest_month = earliest_month.replace(month=earliest_month.month - 1)

    month_labels = []
    income_data = []
    expense_data = []

    current = earliest_month
    for _ in range(months):
        month_start = current
        if current.month == 12:
            next_month = current.replace(year=current.year + 1, month=1)
        else:
            next_month = current.replace(month=current.month + 1)
        month_end = next_month - timedelta(days=1)

        label = current.strftime('%Y-%m')
        month_labels.append(label)

        income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.account_id == user_id,
            Transaction.type == 'income',
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date <= month_end
        ).scalar()

        expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.account_id == user_id,
            Transaction.type == 'expense',
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date <= month_end
        ).scalar()

        income_data.append(float(income))
        expense_data.append(float(expense))

        current = next_month

    return jsonify({
        'labels': month_labels,
        'income': income_data,
        'expense': expense_data
    }), 200


@transactions_bp.route('/category-stats', methods=['GET'])
@login_required
def get_category_stats():
    user_id = get_current_user_id()
    transaction_type = request.args.get('type', 'expense')
    date_str = request.args.get('date', '')

    if date_str:
        try:
            ref_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            ref_date = datetime.now().date()
    else:
        ref_date = datetime.now().date()

    start_date = ref_date.replace(day=1)
    if start_date.month == 12:
        end_date = start_date.replace(year=start_date.year + 1, month=1) - timedelta(days=1)
    else:
        end_date = start_date.replace(month=start_date.month + 1) - timedelta(days=1)

    results = db.session.query(
        Category.name,
        Category.icon,
        func.sum(Transaction.amount).label('total')
    ).join(
        Transaction, Transaction.category_id == Category.id
    ).filter(
        Transaction.account_id == user_id,
        Transaction.type == transaction_type,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).group_by(
        Category.id, Category.name, Category.icon
    ).order_by(
        func.sum(Transaction.amount).desc()
    ).all()

    return jsonify([{
        'name': r.name,
        'icon': r.icon,
        'total': float(r.total or 0)
    } for r in results]), 200
