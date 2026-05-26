<template>
  <div class="budgets-page">
    <div class="card budgets-card">
      <div class="budgets-header">
        <div class="header-left">
          <h2 class="page-title">预算管理</h2>
          <div class="month-selector">
            <button class="month-btn" @click="changeMonth(-1)">
              <span>‹</span>
            </button>
            <span class="month-display">{{ currentYearMonth }}</span>
            <button class="month-btn" @click="changeMonth(1)">
              <span>›</span>
            </button>
          </div>
        </div>
        <div class="header-right">
          <button class="btn btn-secondary copy-btn" @click="copyPreviousMonth" :disabled="copying">
            <span class="btn-icon">📋</span>
            {{ copying ? '复制中...' : '复制上月预算' }}
          </button>
          <button class="btn btn-primary" @click="openAddModal">
            <span class="btn-icon">➕</span>
            添加预算
          </button>
        </div>
      </div>

      <div v-if="loading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="budgets.length === 0" class="empty-state">
        <div class="empty-icon">💰</div>
        <h3>暂无预算设置</h3>
        <p>为各支出分类设置月度预算，帮助您更好地控制开支</p>
        <button class="btn btn-primary" @click="openAddModal" style="margin-top: 16px;">
          开始设置预算
        </button>
      </div>

      <div v-else class="budgets-list">
        <div
          v-for="item in budgets"
          :key="item.id"
          class="budget-item"
        >
          <div class="budget-left">
            <div class="budget-category">
              <span class="category-icon">{{ item.category.icon }}</span>
              <span class="category-name">{{ item.category.name }}</span>
              <span v-if="getAlertLevel(item) === 'warning'" class="alert-badge alert-warning">⚠️ 预警</span>
              <span v-if="getAlertLevel(item) === 'danger'" class="alert-badge alert-danger">🔴 超支</span>
            </div>
            <div class="budget-amounts">
              <span class="budget-label">预算</span>
              <span class="budget-value">¥{{ formatMoney(item.budget_amount) }}</span>
              <span class="budget-separator">/</span>
              <span class="actual-label">实际</span>
              <span
                class="actual-value"
                :class="{ 'over-budget': getActual(item) > item.budget_amount }"
              >
                ¥{{ formatMoney(getActual(item)) }}
              </span>
            </div>
            <div class="progress-bar-wrapper">
              <div
                class="progress-bar"
                :class="getProgressClass(item)"
                :style="{ width: getProgressPercent(item) + '%' }"
              ></div>
            </div>
            <div class="budget-footer">
              <span
                class="remaining"
                :class="{ 'negative': getRemaining(item) < 0 }"
              >
                {{ getRemaining(item) >= 0 ? '剩余' : '超支' }}
                ¥{{ formatMoney(Math.abs(getRemaining(item))) }}
              </span>
              <span class="progress-percent">
                {{ getProgressPercent(item) }}%
              </span>
            </div>
          </div>
          <div class="budget-actions">
            <button class="action-btn edit" @click="openEditModal(item)">
              ✏️
            </button>
            <button class="action-btn delete" @click="handleDelete(item)">
              🗑️
            </button>
          </div>
        </div>
      </div>

      <div v-if="budgets.length > 0" class="budgets-summary">
        <div class="summary-item">
          <span class="summary-label">总预算</span>
          <span class="summary-value">¥{{ formatMoney(totalBudget) }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">总支出</span>
          <span class="summary-value" :class="{ 'over-budget': totalActual > totalBudget }">
            ¥{{ formatMoney(totalActual) }}
          </span>
        </div>
        <div class="summary-item">
          <span class="summary-label">总剩余</span>
          <span
            class="summary-value"
            :class="{ 'negative': totalRemaining < 0 }"
          >
            ¥{{ formatMoney(totalRemaining) }}
          </span>
        </div>
        <div class="summary-item">
          <span class="summary-label">执行率</span>
          <span
            class="summary-value"
            :class="getExecutionRateClass()"
          >
            {{ executionRate }}%
          </span>
        </div>
      </div>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editingBudget ? '编辑预算' : '添加预算' }}</h3>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleSubmit">
            <div class="form-group">
              <label class="form-label">分类</label>
              <select
                v-model="form.category_id"
                class="form-input"
                :disabled="!!editingBudget"
                required
              >
                <option value="" disabled>请选择支出分类</option>
                <option
                  v-for="cat in availableCategories"
                  :key="cat.id"
                  :value="cat.id"
                >
                  {{ cat.icon }} {{ cat.name }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">年月</label>
              <input
                v-model="form.year_month"
                type="month"
                class="form-input"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">预算金额</label>
              <div class="amount-input-wrapper">
                <span class="amount-prefix">¥</span>
                <input
                  v-model="form.budget_amount"
                  type="number"
                  step="0.01"
                  min="0"
                  class="form-input amount-input"
                  placeholder="0.00"
                  required
                />
              </div>
            </div>

            <div v-if="error" class="error-message">{{ error }}</div>

            <div class="form-actions">
              <button
                type="button"
                class="btn btn-secondary"
                @click="closeModal"
              >
                取消
              </button>
              <button
                type="submit"
                class="btn btn-primary"
                :disabled="submitting"
              >
                {{ submitting ? '保存中...' : (editingBudget ? '更新' : '添加') }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="showDeleteConfirm = false">
      <div class="modal modal-sm">
        <div class="modal-header">
          <h3>确认删除</h3>
          <button class="modal-close" @click="showDeleteConfirm = false">×</button>
        </div>
        <div class="modal-body">
          <p>确定要删除「{{ deletingBudget?.category?.name }}」的预算吗？</p>
          <p class="text-secondary">此操作无法撤销。</p>
          <div class="form-actions" style="margin-top: 20px;">
            <button
              type="button"
              class="btn btn-secondary"
              @click="showDeleteConfirm = false"
            >
              取消
            </button>
            <button
              type="button"
              class="btn btn-danger"
              :disabled="deleting"
              @click="confirmDelete"
            >
              {{ deleting ? '删除中...' : '确认删除' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { budgetApi, categoryApi, transactionApi } from '@/api'

const router = useRouter()

const loading = ref(false)
const submitting = ref(false)
const deleting = ref(false)
const copying = ref(false)
const error = ref('')

const currentDate = ref(new Date())
const budgets = ref([])
const categories = ref([])
const categoryStats = ref([])

const showModal = ref(false)
const editingBudget = ref(null)
const deletingBudget = ref(null)
const showDeleteConfirm = ref(false)

const form = reactive({
  category_id: '',
  year_month: '',
  budget_amount: ''
})

const currentYearMonth = computed(() => {
  return currentDate.value.toISOString().slice(0, 7)
})

const totalBudget = computed(() => {
  return budgets.value.reduce((sum, b) => sum + parseFloat(b.budget_amount), 0)
})

const totalActual = computed(() => {
  return budgets.value.reduce((sum, b) => sum + getActual(b), 0)
})

const totalRemaining = computed(() => {
  return totalBudget.value - totalActual.value
})

const executionRate = computed(() => {
  if (totalBudget.value === 0) return 0
  return Math.round((totalActual.value / totalBudget.value) * 100)
})

const availableCategories = computed(() => {
  const expenseCats = categories.value.filter(c => c.type === 'expense')
  if (!editingBudget.value) {
    const existingCatIds = budgets.value.map(b => b.category_id)
    return expenseCats.filter(c => !existingCatIds.includes(c.id))
  }
  return expenseCats
})

function formatMoney(value) {
  return Number(value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function getActual(budget) {
  const stat = categoryStats.value.find(s => s.name === budget.category.name)
  return stat ? stat.total : 0
}

function getRemaining(budget) {
  return parseFloat(budget.budget_amount) - getActual(budget)
}

function getProgressPercent(budget) {
  const budgetAmount = parseFloat(budget.budget_amount)
  if (budgetAmount === 0) return 0
  const percent = Math.round((getActual(budget) / budgetAmount) * 100)
  return Math.min(percent, 100)
}

function getProgressClass(budget) {
  const percent = getProgressPercent(budget)
  if (percent >= 100) return 'danger'
  if (percent >= 80) return 'warning'
  return 'safe'
}

function getExecutionRateClass() {
  const rate = executionRate.value
  if (rate >= 100) return 'rate-danger'
  if (rate >= 80) return 'rate-warning'
  return 'rate-safe'
}

function getAlertLevel(budget) {
  const percent = getProgressPercent(budget)
  if (percent >= 100) return 'danger'
  if (percent >= 80) return 'warning'
  return null
}

async function copyPreviousMonth() {
  copying.value = true
  error.value = ''
  try {
    const { data } = await budgetApi.copyPreviousMonth({ year_month: currentYearMonth.value })
    if (data.copied_count > 0) {
      await loadData()
    } else {
      error.value = data.message || '上月没有预算可复制'
    }
  } catch (e) {
    error.value = e.message || '复制失败'
  } finally {
    copying.value = false
  }
}

function changeMonth(delta) {
  const date = new Date(currentDate.value)
  date.setMonth(date.getMonth() + delta)
  currentDate.value = date
  loadData()
}

async function loadCategories() {
  try {
    const { data } = await categoryApi.list()
    categories.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadBudgets() {
  try {
    const { data } = await budgetApi.list({ year_month: currentYearMonth.value })
    budgets.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadCategoryStats() {
  try {
    const { data } = await transactionApi.categoryStats({
      type: 'expense',
      date: currentDate.value.toISOString().split('T')[0]
    })
    categoryStats.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadData() {
  loading.value = true
  try {
    await Promise.all([loadBudgets(), loadCategoryStats()])
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.category_id = ''
  form.year_month = currentYearMonth.value
  form.budget_amount = ''
  error.value = ''
  editingBudget.value = null
}

function openAddModal() {
  resetForm()
  showModal.value = true
}

function openEditModal(budget) {
  editingBudget.value = budget
  form.category_id = budget.category_id
  form.year_month = budget.year_month
  form.budget_amount = budget.budget_amount
  error.value = ''
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingBudget.value = null
}

async function handleSubmit() {
  if (!form.category_id || !form.year_month || form.budget_amount === '') {
    error.value = '请填写完整信息'
    return
  }

  if (parseFloat(form.budget_amount) < 0) {
    error.value = '预算金额不能为负数'
    return
  }

  submitting.value = true
  error.value = ''

  try {
    if (editingBudget.value) {
      await budgetApi.update(editingBudget.value.id, {
        budget_amount: parseFloat(form.budget_amount)
      })
    } else {
      await budgetApi.create({
        category_id: form.category_id,
        year_month: form.year_month,
        budget_amount: parseFloat(form.budget_amount)
      })
    }
    closeModal()
    await loadData()
  } catch (e) {
    error.value = e.message || '操作失败'
  } finally {
    submitting.value = false
  }
}

function handleDelete(budget) {
  deletingBudget.value = budget
  showDeleteConfirm.value = true
}

async function confirmDelete() {
  if (!deletingBudget.value) return

  deleting.value = true
  try {
    await budgetApi.remove(deletingBudget.value.id)
    showDeleteConfirm.value = false
    deletingBudget.value = null
    await loadData()
  } catch (e) {
    error.value = e.message || '删除失败'
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  await loadCategories()
  await loadData()
})
</script>

<style scoped>
.budgets-page {
  max-width: 900px;
  margin: 0 auto;
}

.budgets-card {
  padding: 24px;
}

.budgets-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.month-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  background-color: var(--bg-secondary);
  padding: 6px 12px;
  border-radius: var(--radius-md);
}

.month-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: var(--bg-tertiary);
  border: none;
  font-size: 18px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.2s;
}

.month-btn:hover {
  background-color: var(--primary-color);
  color: white;
}

.month-display {
  font-size: 16px;
  font-weight: 500;
  min-width: 80px;
  text-align: center;
}

.btn-icon {
  margin-right: 6px;
}

.copy-btn {
  background-color: var(--bg-secondary);
}

.copy-btn:hover:not(:disabled) {
  background-color: var(--primary-color);
  color: white;
}

.loading-state,
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top-color: var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 18px;
  margin-bottom: 8px;
}

.empty-state p {
  color: var(--text-secondary);
}

.budgets-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.budget-item {
  display: flex;
  align-items: stretch;
  gap: 16px;
  padding: 16px;
  background-color: var(--bg-secondary);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
  transition: all 0.2s;
}

.budget-item:hover {
  border-color: var(--primary-color);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.budget-left {
  flex: 1;
  min-width: 0;
}

.budget-category {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.category-icon {
  font-size: 20px;
}

.category-name {
  font-weight: 600;
  font-size: 15px;
}

.alert-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 600;
  margin-left: 8px;
}

.alert-warning {
  background-color: rgba(245, 158, 11, 0.15);
  color: #f59e0b;
}

.alert-danger {
  background-color: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

.budget-amounts {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.budget-label,
.actual-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.budget-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--primary-color);
}

.actual-value {
  font-size: 14px;
  font-weight: 600;
}

.actual-value.over-budget {
  color: var(--danger-color);
}

.budget-separator {
  color: var(--text-light);
}

.progress-bar-wrapper {
  height: 8px;
  background-color: var(--bg-tertiary);
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 6px;
}

.progress-bar {
  height: 100%;
  transition: width 0.3s ease;
  border-radius: 4px;
}

.progress-bar.safe {
  background-color: var(--success-color);
}

.progress-bar.warning {
  background-color: var(--warning-color, #f59e0b);
}

.progress-bar.danger {
  background-color: var(--danger-color);
}

.budget-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

.remaining {
  color: var(--success-color);
}

.remaining.negative {
  color: var(--danger-color);
}

.progress-percent {
  color: var(--text-secondary);
}

.budget-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
}

.action-btn {
  width: 36px;
  height: 36px;
  border: none;
  border-radius: var(--radius-sm);
  background-color: var(--bg-tertiary);
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.action-btn:hover {
  transform: scale(1.1);
}

.action-btn.edit:hover {
  background-color: rgba(59, 130, 246, 0.1);
}

.action-btn.delete:hover {
  background-color: rgba(239, 68, 68, 0.1);
}

.budgets-summary {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.summary-item {
  text-align: center;
}

.summary-label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.summary-value {
  font-size: 18px;
  font-weight: 700;
}

.summary-value.over-budget,
.summary-value.negative {
  color: var(--danger-color);
}

.summary-value.rate-safe {
  color: var(--success-color);
}

.summary-value.rate-warning {
  color: #f59e0b;
}

.summary-value.rate-danger {
  color: var(--danger-color);
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal {
  background-color: var(--bg-primary);
  border-radius: var(--radius-lg);
  width: 100%;
  max-width: 480px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-sm {
  max-width: 400px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.modal-header h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  font-size: 28px;
  cursor: pointer;
  color: var(--text-secondary);
  line-height: 1;
  padding: 0;
}

.modal-close:hover {
  color: var(--text-primary);
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 8px;
  color: var(--text-primary);
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  font-size: 15px;
  background-color: var(--bg-primary);
  color: var(--text-primary);
  transition: border-color 0.2s;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.form-input:disabled {
  background-color: var(--bg-secondary);
  cursor: not-allowed;
}

.amount-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.amount-prefix {
  position: absolute;
  left: 12px;
  color: var(--text-secondary);
  font-size: 15px;
}

.amount-input {
  padding-left: 32px;
}

.error-message {
  background-color: rgba(239, 68, 68, 0.1);
  color: var(--danger-color);
  padding: 10px 12px;
  border-radius: var(--radius-md);
  font-size: 14px;
  margin-bottom: 16px;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.btn {
  padding: 10px 20px;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background-color: var(--primary-color);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-secondary {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
}

.btn-secondary:hover:not(:disabled) {
  background-color: var(--border-color);
}

.btn-danger {
  background-color: var(--danger-color);
  color: white;
}

.btn-danger:hover:not(:disabled) {
  opacity: 0.9;
}

.text-secondary {
  color: var(--text-secondary);
  font-size: 14px;
}

@media (max-width: 640px) {
  .budgets-summary {
    grid-template-columns: repeat(2, 1fr);
  }

  .budget-item {
    flex-direction: column;
  }

  .budget-actions {
    flex-direction: row;
    justify-content: flex-end;
  }

  .header-left {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .budgets-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-right .btn {
    width: 100%;
  }
}
</style>