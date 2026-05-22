<template>
  <div class="add-transaction">
    <div class="card form-card">
      <h2 class="form-title">{{ isEdit ? '编辑记录' : '添加记录' }}</h2>

      <div class="type-tabs">
        <button
          class="tab-btn"
          :class="{ active: form.type === 'expense' }"
          @click="form.type = 'expense'"
        >
          支出
        </button>
        <button
          class="tab-btn"
          :class="{ active: form.type === 'income' }"
          @click="form.type = 'income'"
        >
          收入
        </button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label class="form-label">金额</label>
          <div class="amount-input-wrapper">
            <span class="amount-prefix">¥</span>
            <input
              v-model="form.amount"
              type="number"
              step="0.01"
              min="0.01"
              class="form-input amount-input"
              placeholder="0.00"
              required
            />
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">分类</label>
          <div class="category-grid">
            <div
              v-for="cat in categories"
              :key="cat.id"
              class="category-item"
              :class="{ active: form.category_id === cat.id }"
              @click="form.category_id = cat.id"
            >
              <span class="category-icon">{{ cat.icon }}</span>
              <span class="category-name">{{ cat.name }}</span>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">日期</label>
          <input
            v-model="form.transaction_date"
            type="date"
            class="form-input"
            required
          />
        </div>

        <div class="form-group">
          <label class="form-label">备注（可选）</label>
          <textarea
            v-model="form.note"
            class="form-input"
            rows="3"
            placeholder="添加一些说明..."
          ></textarea>
        </div>

        <div v-if="error" class="error-message">{{ error }}</div>

        <div class="form-actions">
          <button
            type="button"
            class="btn btn-secondary"
            @click="$router.back()"
          >
            取消
          </button>
          <button
            type="submit"
            class="btn btn-primary"
            :disabled="loading"
          >
            {{ loading ? '保存中...' : (isEdit ? '更新' : '添加') }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { categoryApi, transactionApi } from '@/api'

const route = useRoute()
const router = useRouter()

const isEdit = ref(!!route.params.id)
const categories = ref([])
const loading = ref(false)
const error = ref('')

const form = reactive({
  type: 'expense',
  amount: '',
  category_id: null,
  transaction_date: new Date().toISOString().split('T')[0],
  note: ''
})

async function loadCategories() {
  try {
    const { data } = await categoryApi.list({ type: form.type })
    categories.value = data
    if (!form.category_id && data.length > 0) {
      form.category_id = data[0].id
    }
  } catch (e) {
    console.error(e)
  }
}

async function loadTransaction(id) {
  try {
    const { data } = await transactionApi.get(id)
    form.type = data.type
    form.amount = data.amount
    form.category_id = data.category.id
    form.transaction_date = data.transaction_date
    form.note = data.note || ''
  } catch (e) {
    error.value = e.message
  }
}

watch(() => form.type, () => {
  form.category_id = null
  loadCategories()
})

async function handleSubmit() {
  error.value = ''

  if (!form.amount || form.amount <= 0) {
    error.value = '请输入有效金额'
    return
  }

  if (!form.category_id) {
    error.value = '请选择分类'
    return
  }

  loading.value = true

  try {
    const payload = {
      type: form.type,
      amount: parseFloat(form.amount),
      category_id: form.category_id,
      transaction_date: form.transaction_date,
      note: form.note
    }

    if (isEdit.value) {
      await transactionApi.update(route.params.id, payload)
    } else {
      await transactionApi.create(payload)
    }

    router.push('/history')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadCategories()
  if (isEdit.value) {
    await loadTransaction(route.params.id)
  }
})
</script>

<style scoped>
.add-transaction {
  max-width: 600px;
  margin: 0 auto;
}

.form-card {
  padding: 32px;
}

.form-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
}

.type-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  background-color: var(--bg-tertiary);
  padding: 4px;
  border-radius: var(--radius-md);
}

.tab-btn {
  flex: 1;
  padding: 10px;
  background: transparent;
  border-radius: var(--radius-sm);
  font-weight: 500;
  transition: all 0.2s;
}

.tab-btn.active {
  background-color: white;
  box-shadow: var(--shadow-sm);
}

.tab-btn.active:first-child {
  color: var(--danger-color);
}

.tab-btn.active:last-child {
  color: var(--success-color);
}

.amount-input-wrapper {
  position: relative;
}

.amount-prefix {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 18px;
  color: var(--text-light);
}

.amount-input {
  padding-left: 36px;
  font-size: 20px;
  font-weight: 600;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
  gap: 12px;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px;
  background-color: var(--bg-tertiary);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.category-item:hover {
  background-color: var(--border-color);
}

.category-item.active {
  background-color: rgba(79, 70, 229, 0.1);
  border-color: var(--primary-color);
}

.category-icon {
  font-size: 24px;
  margin-bottom: 4px;
}

.category-name {
  font-size: 12px;
  color: var(--text-secondary);
}

.category-item.active .category-name {
  color: var(--primary-color);
  font-weight: 500;
}

.error-message {
  background-color: #fee2e2;
  color: var(--danger-color);
  padding: 10px 14px;
  border-radius: var(--radius-md);
  font-size: 14px;
  margin-bottom: 16px;
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}

.form-actions .btn {
  flex: 1;
  padding: 12px;
  font-size: 16px;
}
</style>
