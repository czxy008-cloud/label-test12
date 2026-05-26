<template>
  <div class="history">
    <div class="card filter-card">
      <div class="filter-row">
        <div class="filter-item">
          <label class="filter-label">类型</label>
          <select v-model="filters.type" class="form-input" @change="loadTransactions">
            <option value="">全部</option>
            <option value="income">收入</option>
            <option value="expense">支出</option>
          </select>
        </div>
        <div class="filter-item">
          <label class="filter-label">分类</label>
          <select v-model="filters.category_id" class="form-input" @change="loadTransactions">
            <option :value="null">全部分类</option>
            <option
              v-for="cat in categories"
              :key="cat.id"
              :value="cat.id"
            >
              {{ cat.icon }} {{ cat.name }}
            </option>
          </select>
        </div>
        <div class="filter-item">
          <label class="filter-label">开始日期</label>
          <input
            v-model="filters.start_date"
            type="date"
            class="form-input"
            @change="loadTransactions"
          />
        </div>
        <div class="filter-item">
          <label class="filter-label">结束日期</label>
          <input
            v-model="filters.end_date"
            type="date"
            class="form-input"
            @change="loadTransactions"
          />
        </div>
      </div>
      <div class="filter-row">
        <div class="filter-item search-item">
          <label class="filter-label">搜索</label>
          <input
            v-model="filters.keyword"
            type="text"
            class="form-input"
            placeholder="搜索备注..."
            @keyup.enter="loadTransactions"
          />
        </div>
        <button class="btn btn-secondary reset-btn" @click="resetFilters">
          重置筛选
        </button>
      </div>
    </div>

    <div class="card list-card">
      <div class="list-header">
        <h3>交易记录</h3>
        <span class="total-count">共 {{ pagination.total }} 条记录</span>
      </div>

      <div v-if="loading" class="loading">加载中...</div>

      <div v-else-if="transactions.length === 0" class="empty-state">
        <div class="empty-state-icon">📭</div>
        <p>暂无交易记录</p>
      </div>

      <div v-else class="transaction-list">
        <div
          v-for="item in transactions"
          :key="item.id"
          class="transaction-item"
        >
          <div class="transaction-icon">{{ item.category.icon }}</div>
          <div class="transaction-main">
            <div class="transaction-top">
              <span class="transaction-category">{{ item.category.name }}</span>
              <span class="tag" :class="`tag-${item.type}`">
                {{ item.type === 'income' ? '收入' : '支出' }}
              </span>
            </div>
            <div class="transaction-bottom">
              <span class="transaction-date">{{ item.transaction_date }}</span>
              <span v-if="item.note" class="transaction-note">{{ item.note }}</span>
            </div>
          </div>
          <div class="transaction-right">
            <div class="transaction-amount" :class="item.type">
              {{ item.type === 'income' ? '+' : '-' }}¥{{ formatMoney(item.amount) }}
            </div>
            <div class="transaction-actions">
              <router-link
                :to="`/add/${item.id}`"
                class="action-btn edit"
              >
                编辑
              </router-link>
              <button
                class="action-btn delete"
                @click="handleDelete(item.id)"
              >
                删除
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-if="pagination.pages > 1" class="pagination">
        <button
          class="page-btn"
          :disabled="pagination.page <= 1"
          @click="changePage(pagination.page - 1)"
        >
          上一页
        </button>
        <span class="page-info">
          {{ pagination.page }} / {{ pagination.pages }}
        </span>
        <button
          class="page-btn"
          :disabled="pagination.page >= pagination.pages"
          @click="changePage(pagination.page + 1)"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { categoryApi, transactionApi } from '@/api'

const route = useRoute()

const transactions = ref([])
const categories = ref([])
const loading = ref(false)
const pagination = ref({
  page: 1,
  per_page: 20,
  total: 0,
  pages: 0
})

const filters = reactive({
  type: '',
  category_id: null,
  start_date: '',
  end_date: '',
  keyword: ''
})

function formatMoney(value) {
  return Number(value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

async function loadCategories() {
  try {
    const { data } = await categoryApi.list()
    categories.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadTransactions() {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      per_page: pagination.value.per_page
    }

    if (filters.type) params.type = filters.type
    if (filters.category_id) params.category_id = filters.category_id
    if (filters.start_date) params.start_date = filters.start_date
    if (filters.end_date) params.end_date = filters.end_date
    if (filters.keyword) params.keyword = filters.keyword

    const { data } = await transactionApi.list(params)
    transactions.value = data.items
    pagination.value = {
      page: data.page,
      per_page: data.per_page,
      total: data.total,
      pages: data.pages
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function changePage(page) {
  pagination.value.page = page
  loadTransactions()
}

function resetFilters() {
  filters.type = ''
  filters.category_id = null
  filters.start_date = ''
  filters.end_date = ''
  filters.keyword = ''
  pagination.value.page = 1
  loadTransactions()
}

async function handleDelete(id) {
  if (!confirm('确定要删除这条记录吗？')) return

  try {
    await transactionApi.remove(id)
    if (transactions.value.length === 1 && pagination.value.page > 1) {
      pagination.value.page--
    }
    loadTransactions()
  } catch (e) {
    alert(e.message)
  }
}

onMounted(async () => {
  await loadCategories()
  const queryCategoryId = route.query.category_id
  if (queryCategoryId) {
    filters.category_id = parseInt(queryCategoryId) || null
  }
  loadTransactions()
})
</script>

<style scoped>
.history {
  max-width: 1000px;
  margin: 0 auto;
}

.filter-card {
  padding: 20px;
  margin-bottom: 20px;
}

.filter-row {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.filter-row:last-child {
  margin-bottom: 0;
}

.filter-item {
  flex: 1;
}

.filter-item.search-item {
  flex: 2;
}

.filter-label {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.reset-btn {
  align-self: flex-end;
  padding: 10px 20px;
}

.list-card {
  padding: 20px;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.list-header h3 {
  font-size: 16px;
  font-weight: 600;
}

.total-count {
  font-size: 14px;
  color: var(--text-light);
}

.transaction-list {
  border-top: 1px solid var(--border-color);
}

.transaction-item {
  display: flex;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid var(--border-color);
}

.transaction-item:last-child {
  border-bottom: none;
}

.transaction-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--bg-tertiary);
  border-radius: var(--radius-md);
  font-size: 22px;
  margin-right: 16px;
  flex-shrink: 0;
}

.transaction-main {
  flex: 1;
  min-width: 0;
}

.transaction-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.transaction-category {
  font-weight: 500;
}

.transaction-bottom {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: var(--text-light);
}

.transaction-note {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 300px;
}

.transaction-right {
  text-align: right;
  flex-shrink: 0;
}

.transaction-amount {
  font-weight: 600;
  font-size: 18px;
  margin-bottom: 6px;
}

.transaction-amount.income {
  color: var(--success-color);
}

.transaction-amount.expense {
  color: var(--danger-color);
}

.transaction-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 4px 10px;
  font-size: 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.action-btn.edit {
  background-color: var(--bg-tertiary);
  color: var(--text-secondary);
}

.action-btn.edit:hover {
  background-color: var(--primary-color);
  color: white;
}

.action-btn.delete {
  background-color: transparent;
  color: var(--danger-color);
}

.action-btn.delete:hover {
  background-color: #fee2e2;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.page-btn {
  padding: 8px 16px;
  background-color: var(--bg-tertiary);
  border-radius: var(--radius-md);
  font-size: 14px;
  transition: all 0.2s;
}

.page-btn:hover:not(:disabled) {
  background-color: var(--primary-color);
  color: white;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 14px;
  color: var(--text-secondary);
}
</style>
