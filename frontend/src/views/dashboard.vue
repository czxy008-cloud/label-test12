<template>
  <div class="dashboard">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">本月结余</div>
        <div class="stat-value">¥{{ formatMoney(summary.balance) }}</div>
      </div>
      <div class="stat-card income">
        <div class="stat-label">本月收入</div>
        <div class="stat-value">¥{{ formatMoney(summary.income) }}</div>
      </div>
      <div class="stat-card expense">
        <div class="stat-label">本月支出</div>
        <div class="stat-value">¥{{ formatMoney(summary.expense) }}</div>
      </div>
    </div>

    <div class="card budget-execution-card" v-if="budgetComparison.items.length > 0">
      <div class="budget-execution-header">
        <h3 class="chart-title">本月预算执行</h3>
        <div class="execution-summary">
          <span class="execution-total">
            总预算 ¥{{ formatMoney(budgetComparison.total_budget) }} /
            已支出 ¥{{ formatMoney(budgetComparison.total_actual) }}
          </span>
        </div>
      </div>
      <div class="budget-execution-grid">
        <div
          v-for="item in budgetComparison.items"
          :key="item.category_id"
          class="execution-card"
          :class="getExecutionCardClass(item)"
          @click="goToCategoryHistory(item.category_id)"
        >
          <div class="execution-card-header">
            <span class="execution-card-icon">{{ item.category_icon }}</span>
            <span class="execution-card-name">{{ item.category_name }}</span>
            <span v-if="item.is_over_budget" class="card-alert-badge alert-danger">超支</span>
            <span v-else-if="getUsagePercent(item) >= 80" class="card-alert-badge alert-warning">预警</span>
          </div>
          <div class="execution-card-body">
            <div class="execution-progress-wrapper">
              <div
                class="execution-progress-bar"
                :class="getProgressClass(item)"
                :style="{ width: Math.min(getUsagePercent(item), 100) + '%' }"
              ></div>
            </div>
            <div class="execution-stats">
              <div class="stat-row">
                <span class="stat-label">已支出</span>
                <span class="stat-value expense">¥{{ formatMoney(item.actual_amount) }}</span>
              </div>
              <div class="stat-row">
                <span class="stat-label">预算</span>
                <span class="stat-value">¥{{ formatMoney(item.budget_amount) }}</span>
              </div>
              <div class="stat-row">
                <span class="stat-label">{{ item.remaining >= 0 ? '剩余' : '超支' }}</span>
                <span class="stat-value" :class="{ 'negative': item.remaining < 0 }">
                  ¥{{ formatMoney(Math.abs(item.remaining)) }}
                </span>
              </div>
            </div>
            <div class="execution-percent">
              {{ getUsagePercent(item) }}%
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="card budget-card" v-if="budgetComparison.items.length > 0">
      <div class="budget-header">
        <h3 class="chart-title">预算执行分析 ({{ budgetComparison.year_month }})</h3>
        <div class="execution-rate" :class="getExecutionRateClass()">
          预算执行率 <span class="rate-value">{{ budgetComparison.execution_rate }}%</span>
        </div>
      </div>
      <div ref="budgetChartRef" class="budget-chart-container"></div>
      <div class="over-budget-section" v-if="budgetComparison.over_budget_items.length > 0">
        <div class="over-budget-title">
          <span class="over-icon">⚠️</span>
          超预算分类清单
        </div>
        <div class="over-budget-list">
          <div
            v-for="item in budgetComparison.over_budget_items"
            :key="item.category_id"
            class="over-budget-item"
          >
            <div class="over-item-left">
              <span class="over-item-icon">{{ item.category_icon }}</span>
              <span class="over-item-name">{{ item.category_name }}</span>
            </div>
            <div class="over-item-right">
              <span class="over-budget-tag">超支 ¥{{ formatMoney(item.over_amount) }}</span>
              <span class="over-percentage">+{{ item.over_percentage }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="card budget-empty-card" v-else>
      <div class="budget-empty-content">
        <div class="budget-empty-icon">💰</div>
        <h3 class="budget-empty-title">还没有设置预算</h3>
        <p class="budget-empty-desc">为各支出分类设置月度预算，自动跟踪消费进度，帮助您控制开支、避免超支。</p>
        <router-link to="/budgets" class="btn btn-primary budget-empty-btn">
          <span>去设置预算</span>
          <span class="arrow">→</span>
        </router-link>
      </div>
    </div>

    <div class="charts-section">
      <div class="card chart-card">
        <h3 class="chart-title">月度收支趋势</h3>
        <div ref="trendChartRef" class="chart-container"></div>
      </div>
      <div class="card chart-card">
        <h3 class="chart-title">本月支出分类</h3>
        <div ref="categoryChartRef" class="chart-container"></div>
      </div>
    </div>

    <div class="card recent-section">
      <div class="section-header">
        <h3>最近记录</h3>
        <router-link to="/history" class="view-all">查看全部</router-link>
      </div>
      <div v-if="recentTransactions.length === 0" class="empty-state">
        <div class="empty-state-icon">📝</div>
        <p>还没有交易记录</p>
        <router-link to="/add" class="btn btn-primary" style="margin-top: 16px;">添加第一笔记录</router-link>
      </div>
      <div v-else class="transaction-list">
        <div
          v-for="item in recentTransactions"
          :key="item.id"
          class="transaction-item"
        >
          <div class="transaction-icon">{{ item.category.icon }}</div>
          <div class="transaction-info">
            <div class="transaction-category">{{ item.category.name }}</div>
            <div class="transaction-date">{{ item.transaction_date }}</div>
          </div>
          <div class="transaction-note" v-if="item.note">{{ item.note }}</div>
          <div class="transaction-amount" :class="item.type">
            {{ item.type === 'income' ? '+' : '-' }}¥{{ formatMoney(item.amount) }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { transactionApi, budgetApi } from '@/api'

const router = useRouter()

const trendChartRef = ref(null)
const categoryChartRef = ref(null)
const budgetChartRef = ref(null)
let trendChart = null
let categoryChart = null
let budgetChart = null

const summary = ref({ income: 0, expense: 0, balance: 0 })
const recentTransactions = ref([])
const budgetComparison = ref({
  year_month: '',
  total_budget: 0,
  total_actual: 0,
  execution_rate: 0,
  items: [],
  over_budget_items: []
})

function formatMoney(value) {
  return Number(value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function getExecutionRateClass() {
  const rate = budgetComparison.value.execution_rate
  if (rate >= 100) return 'rate-danger'
  if (rate >= 80) return 'rate-warning'
  return 'rate-safe'
}

function getUsagePercent(item) {
  if (item.budget_amount === 0) return 0
  return Math.round((item.actual_amount / item.budget_amount) * 100)
}

function getProgressClass(item) {
  const percent = getUsagePercent(item)
  if (percent >= 100) return 'progress-danger'
  if (percent >= 80) return 'progress-warning'
  return 'progress-safe'
}

function getExecutionCardClass(item) {
  if (item.is_over_budget) return 'card-danger'
  if (getUsagePercent(item) >= 80) return 'card-warning'
  return ''
}

function goToCategoryHistory(categoryId) {
  router.push({ path: '/history', query: { category_id: categoryId } })
}

async function loadSummary() {
  try {
    const { data } = await transactionApi.summary({ period: 'month' })
    summary.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadRecentTransactions() {
  try {
    const { data } = await transactionApi.list({ page: 1, per_page: 5 })
    recentTransactions.value = data.items
  } catch (e) {
    console.error(e)
  }
}

async function loadBudgetComparison() {
  try {
    const { data } = await budgetApi.comparison()
    budgetComparison.value = data
  } catch (e) {
    console.error(e)
  }
}

function initTrendChart() {
  if (!trendChartRef.value) return

  trendChart = echarts.init(trendChartRef.value)

  transactionApi.monthlyTrend({ months: 6 }).then(({ data }) => {
    trendChart.setOption({
      tooltip: {
        trigger: 'axis',
        formatter: '{b}<br/>{a}: ¥{c}'
      },
      legend: {
        data: ['收入', '支出'],
        bottom: 0
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        top: '10%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: data.labels,
        axisLine: { lineStyle: { color: '#ddd' } }
      },
      yAxis: {
        type: 'value',
        axisLabel: {
          formatter: '¥{value}'
        },
        splitLine: { lineStyle: { color: '#eee' } }
      },
      series: [
        {
          name: '收入',
          type: 'line',
          smooth: true,
          data: data.income,
          itemStyle: { color: '#10b981' },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(16, 185, 129, 0.3)' },
              { offset: 1, color: 'rgba(16, 185, 129, 0.05)' }
            ])
          }
        },
        {
          name: '支出',
          type: 'line',
          smooth: true,
          data: data.expense,
          itemStyle: { color: '#ef4444' },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(239, 68, 68, 0.3)' },
              { offset: 1, color: 'rgba(239, 68, 68, 0.05)' }
            ])
          }
        }
      ]
    })
  }).catch(e => console.error(e))
}

function initCategoryChart() {
  if (!categoryChartRef.value) return

  categoryChart = echarts.init(categoryChartRef.value)

  transactionApi.categoryStats({ type: 'expense' }).then(({ data }) => {
    if (data.length === 0) {
      categoryChart.setOption({
        title: {
          text: '暂无支出数据',
          left: 'center',
          top: 'center',
          textStyle: { color: '#999', fontSize: 14 }
        }
      })
      return
    }

    categoryChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: ¥{c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: '5%',
        top: 'center',
        itemWidth: 12,
        itemHeight: 12
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 6,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        data: data.map(item => ({
          name: `${item.icon} ${item.name}`,
          value: item.total
        }))
      }]
    })
  }).catch(e => console.error(e))
}

function initBudgetChart() {
  if (!budgetChartRef.value) return

  budgetChart = echarts.init(budgetChartRef.value)

  const items = budgetComparison.value.items
  if (items.length === 0) {
    budgetChart.setOption({
      title: {
        text: '暂无预算数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      }
    })
    return
  }

  const categories = items.map(item => item.category_name)
  const budgetData = items.map(item => item.budget_amount)
  const actualData = items.map((item, index) => ({
    value: item.actual_amount,
    itemStyle: {
      color: item.is_over_budget ? '#ef4444' : '#1e40af'
    }
  }))

  budgetChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params) {
        let result = params[0].name + '<br/>'
        params.forEach(p => {
          const marker = p.marker
          const name = p.seriesName
          const value = '¥' + Number(p.value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
          result += marker + name + ': ' + value + '<br/>'
        })
        const item = budgetComparison.value.items.find(i => i.category_name === params[0].name)
        if (item) {
          result += '<br/>'
          if (item.is_over_budget) {
            result += '<span style="color:#ef4444">⚠️ 超支 ¥' + formatMoney(item.over_amount) + ' (+' + item.over_percentage + '%)</span>'
          } else {
            result += '<span style="color:#10b981">✅ 剩余 ¥' + formatMoney(item.remaining) + '</span>'
          }
        }
        return result
      }
    },
    legend: {
      data: ['预算金额', '实际支出'],
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: categories,
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: {
        interval: 0,
        rotate: categories.length > 6 ? 30 : 0
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '¥{value}'
      },
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [
      {
        name: '预算金额',
        type: 'bar',
        data: budgetData,
        itemStyle: {
          color: '#93c5fd',
          borderRadius: [4, 4, 0, 0]
        },
        barGap: '0%',
        barCategoryGap: '40%'
      },
      {
        name: '实际支出',
        type: 'bar',
        data: actualData,
        itemStyle: {
          borderRadius: [4, 4, 0, 0]
        },
        barGap: '0%',
        barCategoryGap: '40%'
      }
    ]
  })
}

function handleResize() {
  trendChart?.resize()
  categoryChart?.resize()
  budgetChart?.resize()
}

onMounted(async () => {
  await loadSummary()
  await loadRecentTransactions()
  await loadBudgetComparison()
  await nextTick()
  initTrendChart()
  initCategoryChart()
  initBudgetChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  categoryChart?.dispose()
  budgetChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: white;
  border-radius: var(--radius-lg);
  padding: 24px;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-card.income {
  background: linear-gradient(135deg, #10b981, #14b8a6);
}

.stat-card.expense {
  background: linear-gradient(135deg, #ef4444, #f97316);
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
}

.budget-card {
  padding: 20px;
  margin-bottom: 24px;
}

.budget-empty-card {
  padding: 40px 20px;
  margin-bottom: 24px;
  text-align: center;
}

.budget-empty-content {
  max-width: 500px;
  margin: 0 auto;
}

.budget-empty-icon {
  font-size: 56px;
  margin-bottom: 16px;
}

.budget-empty-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 8px 0;
  color: var(--text-primary);
}

.budget-empty-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 24px 0;
  line-height: 1.6;
}

.budget-empty-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 28px;
  font-size: 15px;
  text-decoration: none;
}

.budget-empty-btn .arrow {
  transition: transform 0.2s;
}

.budget-empty-btn:hover .arrow {
  transform: translateX(3px);
}

.budget-execution-card {
  padding: 20px;
  margin-bottom: 24px;
}

.budget-execution-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.execution-summary {
  font-size: 14px;
  color: var(--text-secondary);
}

.execution-total {
  font-weight: 500;
}

.budget-execution-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}

.execution-card {
  background-color: var(--bg-secondary);
  border-radius: var(--radius-md);
  padding: 16px;
  border: 1px solid var(--border-color);
  cursor: pointer;
  transition: all 0.2s;
}

.execution-card:hover {
  border-color: var(--primary-color);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transform: translateY(-2px);
}

.execution-card.card-warning {
  border-color: rgba(245, 158, 11, 0.4);
  background-color: rgba(245, 158, 11, 0.03);
}

.execution-card.card-danger {
  border-color: rgba(239, 68, 68, 0.4);
  background-color: rgba(239, 68, 68, 0.03);
}

.execution-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.execution-card-icon {
  font-size: 22px;
}

.execution-card-name {
  font-weight: 600;
  font-size: 15px;
  flex: 1;
}

.card-alert-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 600;
}

.card-alert-badge.alert-warning {
  background-color: rgba(245, 158, 11, 0.15);
  color: #f59e0b;
}

.card-alert-badge.alert-danger {
  background-color: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

.execution-card-body {
  position: relative;
}

.execution-progress-wrapper {
  height: 6px;
  background-color: var(--bg-tertiary);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 12px;
}

.execution-progress-bar {
  height: 100%;
  transition: width 0.3s ease;
  border-radius: 3px;
}

.execution-progress-bar.progress-safe {
  background-color: var(--success-color);
}

.execution-progress-bar.progress-warning {
  background-color: #f59e0b;
}

.execution-progress-bar.progress-danger {
  background-color: var(--danger-color);
}

.execution-stats {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
}

.stat-row .stat-label {
  color: var(--text-secondary);
}

.stat-row .stat-value {
  font-weight: 500;
}

.stat-row .stat-value.expense {
  color: var(--danger-color);
}

.stat-row .stat-value.negative {
  color: var(--danger-color);
}

.execution-percent {
  position: absolute;
  top: -4px;
  right: 0;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}

.execution-card.card-warning .execution-percent {
  color: #f59e0b;
}

.execution-card.card-danger .execution-percent {
  color: var(--danger-color);
}

.budget-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.execution-rate {
  font-size: 14px;
  padding: 6px 16px;
  border-radius: 20px;
  font-weight: 500;
}

.execution-rate .rate-value {
  font-weight: 700;
  margin-left: 4px;
}

.rate-safe {
  background-color: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.rate-warning {
  background-color: rgba(245, 158, 11, 0.1);
  color: #f59e0b;
}

.rate-danger {
  background-color: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.budget-chart-container {
  height: 320px;
}

.over-budget-section {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.over-budget-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.over-icon {
  font-size: 16px;
}

.over-budget-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.over-budget-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background-color: rgba(239, 68, 68, 0.05);
  border-radius: var(--radius-md);
  border: 1px solid rgba(239, 68, 68, 0.15);
  transition: background-color 0.2s;
}

.over-budget-item:hover {
  background-color: rgba(239, 68, 68, 0.08);
}

.over-item-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.over-item-icon {
  font-size: 20px;
}

.over-item-name {
  font-weight: 500;
  color: var(--text-primary);
}

.over-item-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.over-budget-tag {
  font-size: 13px;
  color: #ef4444;
  font-weight: 600;
}

.over-percentage {
  font-size: 12px;
  padding: 2px 8px;
  background-color: #ef4444;
  color: white;
  border-radius: 10px;
  font-weight: 600;
}

.charts-section {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  padding: 20px;
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.chart-container {
  height: 300px;
}

.recent-section {
  padding: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h3 {
  font-size: 16px;
  font-weight: 600;
}

.view-all {
  color: var(--primary-color);
  font-size: 14px;
}

.view-all:hover {
  text-decoration: underline;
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
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--bg-tertiary);
  border-radius: var(--radius-md);
  font-size: 20px;
  margin-right: 16px;
}

.transaction-info {
  flex: 1;
}

.transaction-category {
  font-weight: 500;
  margin-bottom: 2px;
}

.transaction-date {
  font-size: 12px;
  color: var(--text-light);
}

.transaction-note {
  flex: 1;
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.transaction-amount {
  font-weight: 600;
  font-size: 16px;
}

.transaction-amount.income {
  color: var(--success-color);
}

.transaction-amount.expense {
  color: var(--danger-color);
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .charts-section {
    grid-template-columns: 1fr;
  }

  .budget-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .over-budget-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .over-item-right {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>